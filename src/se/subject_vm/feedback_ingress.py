"""Role-neutral objective feedback ingress for Subject VM.

FB-I1 stores the latest settled own Action plus continuous Objective-Fact.
The interaction extension may additionally expose every low-semantic carrier
delivered by the ordinary A6/A9 reception owner on this activation tick.  It
never exposes event/relation identity, selects a causal event, or assigns
reward/value/good-bad meaning.  The carrier is only raw graph input from which
an evolvable network may or may not form useful correspondence.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np

from .config import (
    SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    subject_vm_candidate_residual_feedback_start,
    subject_vm_candidate_residual_identity_ingress_enabled,
    subject_vm_candidate_residual_ingress_enabled,
    subject_vm_candidate_residual_segment_width,
    subject_vm_feedback_event_width,
    subject_vm_prediction_error_feedback_start,
    subject_vm_prediction_error_ingress_enabled,
    subject_vm_recalled_prediction_error_feedback_start,
    subject_vm_recalled_prediction_error_ingress_enabled,
)
from .modulation import objective_fact_vector
from .trace import SubjectVMObjectiveEventBatch



class _KnowledgeResponseObservation(Protocol):
    tick: int
    holder_subject_ids: np.ndarray
    holder_starts: np.ndarray
    holder_counts: np.ndarray
    context_keys: np.ndarray
    action_ids: np.ndarray
    outcome_vectors: np.ndarray

class _InteractionReceptionBatch(Protocol):
    tick: int
    event_ids: np.ndarray
    receiver_entity_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    interaction_ticks: np.ndarray
    carrier_values: np.ndarray

    @property
    def size(self) -> int: ...


class _PredictionErrorObservation(Protocol):
    owner_entity_id: np.ndarray
    owner_subject_id: np.ndarray
    error_valid: np.ndarray
    error_event_id: np.ndarray
    error_tick: np.ndarray
    error_values: np.ndarray


class _RecalledPredictionEvidenceObservation(Protocol):
    rows: np.ndarray
    requested_event_ids: np.ndarray
    available: np.ndarray
    event_ticks: np.ndarray
    error_values: np.ndarray


@dataclass(frozen=True)
class SubjectVMFeedbackIngressBatch:
    """One-step feedback values aligned to an activation row batch."""

    tick: int
    rows: np.ndarray
    selected: np.ndarray
    event_ids: np.ndarray
    event_ticks: np.ndarray
    action_ids: np.ndarray
    prediction_error_selected: np.ndarray
    recalled_prediction_error_selected: np.ndarray
    recalled_prediction_error_event_ids: np.ndarray
    recalled_prediction_error_event_ticks: np.ndarray
    values: np.ndarray


@dataclass(frozen=True)
class SubjectVMFeedbackPhysicalCostBatch:
    """Content-independent FB-I2 cost aligned to an activation row batch."""

    tick: int
    rows: np.ndarray
    active_path_count: np.ndarray
    counted_cost_units: np.ndarray
    energy_cost: np.ndarray

    @property
    def total_active_paths(self) -> int:
        return int(np.sum(self.active_path_count, dtype=np.int64))

    @property
    def total_counted_cost_units(self) -> int:
        return int(np.sum(self.counted_cost_units, dtype=np.int64))

    @property
    def total_physical_energy(self) -> float:
        return float(np.sum(self.energy_cost, dtype=np.float64))


@dataclass
class SubjectVMFeedbackIngressAccounting:
    activation_batches: int = 0
    activated_rows: int = 0
    selected_feedback_rows: int = 0
    selected_prediction_error_rows: int = 0
    selected_recalled_prediction_error_rows: int = 0
    active_path_units: int = 0
    counted_cost_units: int = 0
    physical_energy: float = 0.0
    inherited_births: int = 0
    mutated_births: int = 0
    port_mutations: int = 0
    gate_mutations: int = 0
    neutralized_excess_paths: int = 0

    def record_activation(
        self,
        feedback: SubjectVMFeedbackIngressBatch,
        cost: SubjectVMFeedbackPhysicalCostBatch,
    ) -> None:
        self.activation_batches += 1
        self.activated_rows += int(feedback.rows.size)
        self.selected_feedback_rows += int(np.count_nonzero(feedback.selected))
        self.selected_prediction_error_rows += int(np.count_nonzero(feedback.prediction_error_selected))
        self.selected_recalled_prediction_error_rows += int(
            np.count_nonzero(feedback.recalled_prediction_error_selected)
        )
        self.active_path_units += cost.total_active_paths
        self.counted_cost_units += cost.total_counted_cost_units
        self.physical_energy += cost.total_physical_energy


def build_feedback_physical_cost_batch(
    storage: object, *, rows: np.ndarray, tick: int
) -> SubjectVMFeedbackPhysicalCostBatch:
    """Price configured expressed feedback paths without inspecting content."""
    normalized = storage._rows(rows)
    cfg = storage.cfg.feedback_ingress
    active_counts = np.zeros(normalized.size, dtype=np.uint16)
    for index, row in enumerate(normalized.tolist()):
        active = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_feedback_port[row] >= 0)
        )
        if active.size > int(cfg.max_ingress_paths):
            raise ValueError("subject_vm feedback ingress path count exceeds config")
        active_counts[index] = np.uint16(active.size)
    physical = cfg.physical_cost
    if physical.enabled:
        units = active_counts.astype(np.int64) * int(physical.active_path_cost_units)
        energy = units.astype(np.float64) * float(physical.energy_per_cost_unit)
    else:
        units = np.zeros(normalized.size, dtype=np.int64)
        energy = np.zeros(normalized.size, dtype=np.float64)
    return SubjectVMFeedbackPhysicalCostBatch(
        tick=int(tick),
        rows=normalized.copy(),
        active_path_count=active_counts,
        counted_cost_units=units,
        energy_cost=energy,
    )


def commit_latest_objective_feedback(
    storage: object,
    batch: SubjectVMObjectiveEventBatch,
) -> None:
    """Overwrite each row's one-step feedback carrier with a settled event."""
    rows = storage._rows(batch.rows)
    count = int(rows.size)
    event_ids = np.asarray(batch.event_ids, dtype=np.uint64)
    entity_ids = np.asarray(batch.entity_ids, dtype=np.uint64)
    subject_ids = np.asarray(batch.subject_ids, dtype=np.uint64)
    action_ids = np.asarray(batch.action_ids, dtype=np.int16)
    if event_ids.shape != (count,) or entity_ids.shape != (count,) or subject_ids.shape != (count,):
        raise ValueError("subject_vm feedback event identity batch shape mismatch")
    if action_ids.shape != (count,):
        raise ValueError("subject_vm feedback action batch shape mismatch")
    if np.any(event_ids == 0):
        raise ValueError("subject_vm feedback event IDs must be nonzero")
    if np.any(action_ids < 0) or np.any(action_ids >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        raise ValueError("subject_vm feedback action is outside the Action width")
    if not np.array_equal(storage.owner_entity_id[rows], entity_ids):
        raise ValueError("subject_vm feedback entity ownership is stale")
    if not np.array_equal(storage.owner_subject_id[rows], subject_ids):
        raise ValueError("subject_vm feedback subject ownership is stale")

    objective_delta = np.asarray(batch.objective_delta, dtype=np.float32)
    resource_delta = np.asarray(batch.resolution_resource_delta, dtype=np.float32)
    internal_delta = np.asarray(
        batch.resolution_internal_resource_delta, dtype=np.float32
    )
    energy_cost = np.asarray(batch.resolution_energy_cost, dtype=np.float32)
    if objective_delta.shape[0] != count or resource_delta.shape != (count, 4):
        raise ValueError("subject_vm feedback objective batch shape mismatch")
    if internal_delta.shape != (count, 4) or energy_cost.shape != (count,):
        raise ValueError("subject_vm feedback resolution batch shape mismatch")

    for index, row in enumerate(rows.tolist()):
        facts = objective_fact_vector(
            objective_delta=objective_delta[index],
            resource_delta=resource_delta[index],
            internal_resource_delta=internal_delta[index],
            energy_cost=float(energy_cost[index]),
        )
        storage.feedback_valid[row] = True
        storage.feedback_event_id[row] = event_ids[index]
        storage.feedback_event_tick[row] = np.int64(batch.tick)
        storage.feedback_action_id[row] = action_ids[index]
        storage.feedback_fact[row] = facts.astype(np.float32)


def read_latest_objective_feedback(
    storage: object,
    *,
    rows: np.ndarray,
    tick: int,
    fact_clip: float,
    interaction_reception: _InteractionReceptionBatch | None = None,
    knowledge_response: _KnowledgeResponseObservation | None = None,
    prediction_error: _PredictionErrorObservation | None = None,
    recalled_prediction_evidence: _RecalledPredictionEvidenceObservation | None = None,
    candidate_residual_batch: Any = None,
) -> SubjectVMFeedbackIngressBatch:
    """Read the latest settled event only when it strictly predates activation."""
    normalized = storage._rows(rows)
    if not np.isfinite(fact_clip) or float(fact_clip) <= 0.0:
        raise ValueError("subject_vm feedback fact_clip must be positive and finite")

    count = int(normalized.size)
    selected = np.zeros(count, dtype=bool)
    event_ids = np.zeros(count, dtype=np.uint64)
    event_ticks = np.full(count, -1, dtype=np.int64)
    action_ids = np.full(count, -1, dtype=np.int16)
    prediction_error_selected = np.zeros(count, dtype=bool)
    recalled_prediction_error_selected = np.zeros(count, dtype=bool)
    recalled_prediction_error_event_ids = np.zeros(count, dtype=np.uint64)
    recalled_prediction_error_event_ticks = np.full(count, -1, dtype=np.int64)
    feedback_width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)
    values = np.zeros((count, feedback_width), dtype=np.float32)

    for index, row in enumerate(normalized.tolist()):
        if not bool(storage.feedback_valid[row]):
            continue
        event_tick = int(storage.feedback_event_tick[row])
        if event_tick >= int(tick):
            raise ValueError("subject_vm feedback event must strictly predate activation tick")
        event_id = int(storage.feedback_event_id[row])
        action_id = int(storage.feedback_action_id[row])
        if event_id <= 0 or not 0 <= action_id < SUBJECT_VM_FEEDBACK_ACTION_WIDTH:
            raise ValueError("subject_vm feedback carrier identity is invalid")
        facts = np.asarray(storage.feedback_fact[row], dtype=np.float32)
        if facts.shape != (SUBJECT_VM_MODULATION_FACT_WIDTH,) or np.any(~np.isfinite(facts)):
            raise ValueError("subject_vm feedback fact carrier is invalid")
        values[index, action_id] = np.float32(1.0)
        values[
            index, SUBJECT_VM_FEEDBACK_ACTION_WIDTH:SUBJECT_VM_FEEDBACK_EVENT_WIDTH
        ] = np.clip(facts, -float(fact_clip), float(fact_clip)).astype(np.float32)
        selected[index] = True
        event_ids[index] = np.uint64(event_id)
        event_ticks[index] = np.int64(event_tick)
        action_ids[index] = np.int16(action_id)

    slots = int(storage.cfg.feedback_ingress.interaction_event_slots)
    if slots:
        if interaction_reception is None:
            raise ValueError("interaction feedback slots require current reception batch")
        if int(interaction_reception.tick) != int(tick):
            raise ValueError("interaction feedback reception batch must match activation tick")
        event_values = np.asarray(interaction_reception.event_ids, dtype=np.uint64)
        receiver_entities = np.asarray(
            interaction_reception.receiver_entity_ids, dtype=np.uint64
        )
        receiver_subjects = np.asarray(
            interaction_reception.receiver_subject_ids, dtype=np.uint64
        )
        interaction_ticks = np.asarray(
            interaction_reception.interaction_ticks, dtype=np.int64
        )
        carriers = np.asarray(interaction_reception.carrier_values, dtype=np.float32)
        reception_count = int(interaction_reception.size)
        expected_vector = (reception_count,)
        if (
            event_values.shape != expected_vector
            or receiver_entities.shape != expected_vector
            or receiver_subjects.shape != expected_vector
            or interaction_ticks.shape != expected_vector
            or carriers.shape
            != (reception_count, SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)
        ):
            raise ValueError("interaction feedback reception batch shape mismatch")
        if np.any(event_values == 0) or np.any(receiver_subjects == 0):
            raise ValueError("interaction feedback reception requires stable identities")
        if np.any(interaction_ticks >= int(tick)):
            raise ValueError("interaction feedback event must predate activation tick")
        if np.any(~np.isfinite(carriers)):
            raise ValueError("interaction feedback carrier must be finite")

        row_by_subject = {
            int(storage.owner_subject_id[row]): (index, row)
            for index, row in enumerate(normalized.tolist())
        }
        used_slots = np.zeros(count, dtype=np.int16)
        for reception_index in range(reception_count):
            subject_id = int(receiver_subjects[reception_index])
            mapped = row_by_subject.get(subject_id)
            if mapped is None:
                continue
            row_index, row = mapped
            if int(storage.owner_entity_id[row]) != int(receiver_entities[reception_index]):
                raise ValueError("interaction feedback entity ownership is stale")
            slot = int(used_slots[row_index])
            if slot >= slots:
                raise ValueError(
                    "interaction feedback reception exceeds configured all-event slots"
                )
            start = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + (
                slot * SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
            )
            stop = start + SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
            values[row_index, start:stop] = carriers[reception_index]
            used_slots[row_index] = np.int16(slot + 1)
            selected[row_index] = True

    knowledge_slots = int(storage.cfg.feedback_ingress.knowledge_response_slots)
    if knowledge_slots:
        if knowledge_response is None:
            raise ValueError("knowledge response slots require current knowledge observation")
        if int(knowledge_response.tick) > int(tick):
            raise ValueError("knowledge response observation cannot come from the future")
        holders = np.asarray(knowledge_response.holder_subject_ids, dtype=np.uint64)
        starts = np.asarray(knowledge_response.holder_starts, dtype=np.int32)
        counts = np.asarray(knowledge_response.holder_counts, dtype=np.int32)
        contexts = np.asarray(knowledge_response.context_keys, dtype=np.uint64)
        knowledge_actions = np.asarray(knowledge_response.action_ids, dtype=np.int16)
        outcomes = np.asarray(knowledge_response.outcome_vectors, dtype=np.float32)
        if holders.shape != starts.shape or holders.shape != counts.shape:
            raise ValueError("knowledge response holder segments are malformed")
        if contexts.shape != knowledge_actions.shape or outcomes.shape != (contexts.size, SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH):
            raise ValueError("knowledge response copy arrays are malformed")
        if np.any(holders == 0) or np.any(counts < 0) or np.any(starts < 0):
            raise ValueError("knowledge response holder segments contain invalid identities")
        if np.any(knowledge_actions < 0) or np.any(knowledge_actions >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
            raise ValueError("knowledge response action identity is outside Action width")
        if np.any(~np.isfinite(outcomes)):
            raise ValueError("knowledge response outcomes must be finite")
        holder_segment = {
            int(holder): (int(start), int(count))
            for holder, start, count in zip(holders.tolist(), starts.tolist(), counts.tolist(), strict=True)
        }
        base = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + (
            int(storage.cfg.feedback_ingress.interaction_event_slots)
            * SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH
        )
        outcome_clip = float(storage.cfg.feedback_ingress.knowledge_outcome_clip)
        for row_index, row in enumerate(normalized.tolist()):
            segment = holder_segment.get(int(storage.owner_subject_id[row]))
            if segment is None:
                continue
            start, count = segment
            if count > knowledge_slots:
                raise ValueError(
                    "knowledge response holder copy count exceeds configured all-copy slots"
                )
            if start + count > contexts.size:
                raise ValueError("knowledge response holder segment exceeds copy arrays")
            for slot in range(count):
                copy_row = start + slot
                carrier_start = base + slot * SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH
                context = int(contexts[copy_row])
                for bit in range(SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS):
                    values[row_index, carrier_start + bit] = np.float32((context >> bit) & 1)
                action_start = carrier_start + SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS
                values[row_index, action_start + int(knowledge_actions[copy_row])] = np.float32(1.0)
                outcome_start = action_start + SUBJECT_VM_FEEDBACK_ACTION_WIDTH
                values[
                    row_index, outcome_start : outcome_start + SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH
                ] = np.clip(
                    outcomes[copy_row], -outcome_clip, outcome_clip
                ).astype(np.float32)
            if count:
                selected[row_index] = True

    if subject_vm_prediction_error_ingress_enabled(storage.cfg.feedback_ingress):
        if prediction_error is None:
            raise ValueError("prediction error ingress requires current prediction owner state")
        owner_entities = np.asarray(prediction_error.owner_entity_id, dtype=np.uint64)
        owner_subjects = np.asarray(prediction_error.owner_subject_id, dtype=np.uint64)
        error_valid = np.asarray(prediction_error.error_valid, dtype=bool)
        error_event_ids = np.asarray(prediction_error.error_event_id, dtype=np.uint64)
        error_ticks = np.asarray(prediction_error.error_tick, dtype=np.int64)
        error_values = np.asarray(prediction_error.error_values, dtype=np.float32)
        capacity = int(storage.entity_capacity)
        if (
            owner_entities.shape != (capacity,)
            or owner_subjects.shape != (capacity,)
            or error_valid.shape != (capacity,)
            or error_event_ids.shape != (capacity,)
            or error_ticks.shape != (capacity,)
            or error_values.shape != (capacity, SUBJECT_VM_MODULATION_FACT_WIDTH)
        ):
            raise ValueError("prediction error owner state shape mismatch")
        if np.any(~np.isfinite(error_values)):
            raise ValueError("prediction error owner values must be finite")
        error_start = subject_vm_prediction_error_feedback_start(storage.cfg.feedback_ingress)
        error_stop = error_start + SUBJECT_VM_MODULATION_FACT_WIDTH
        error_clip = float(storage.cfg.feedback_ingress.prediction_error_clip)
        for index, row in enumerate(normalized.tolist()):
            if not bool(storage.feedback_valid[row]):
                continue
            if int(owner_entities[row]) != int(storage.owner_entity_id[row]):
                raise ValueError("prediction error entity ownership is stale")
            if int(owner_subjects[row]) != int(storage.owner_subject_id[row]):
                raise ValueError("prediction error subject ownership is stale")
            if not bool(error_valid[row]):
                continue
            if (
                int(error_event_ids[row]) != int(event_ids[index])
                or int(error_ticks[row]) != int(event_ticks[index])
            ):
                # The prediction owner intentionally retains the last settled error.
                # A newer ObjectiveEvent without a matching prediction settlement must
                # not accidentally consume that stale error.
                continue
            values[index, error_start:error_stop] = np.clip(
                error_values[row], -error_clip, error_clip
            ).astype(np.float32)
            prediction_error_selected[index] = True

    if subject_vm_recalled_prediction_error_ingress_enabled(storage.cfg.feedback_ingress):
        if recalled_prediction_evidence is None:
            raise ValueError(
                "recalled prediction error ingress requires Shared Recall prediction evidence"
            )
        evidence_rows = np.asarray(recalled_prediction_evidence.rows, dtype=np.int32)
        requested_event_ids = np.asarray(
            recalled_prediction_evidence.requested_event_ids, dtype=np.uint64
        )
        evidence_available = np.asarray(recalled_prediction_evidence.available, dtype=bool)
        evidence_ticks = np.asarray(recalled_prediction_evidence.event_ticks, dtype=np.int64)
        evidence_errors = np.asarray(recalled_prediction_evidence.error_values, dtype=np.float32)
        if (
            evidence_rows.shape != normalized.shape
            or not np.array_equal(evidence_rows, normalized)
            or requested_event_ids.shape != (count,)
            or evidence_available.shape != (count,)
            or evidence_ticks.shape != (count,)
            or evidence_errors.shape != (count, SUBJECT_VM_MODULATION_FACT_WIDTH)
        ):
            raise ValueError("recalled prediction error evidence shape/row mismatch")
        if np.any(~np.isfinite(evidence_errors)):
            raise ValueError("recalled prediction error values must be finite")
        if np.any(evidence_available & (requested_event_ids == 0)):
            raise ValueError("available recalled prediction error requires event identity")
        if np.any(evidence_available & (evidence_ticks < 0)):
            raise ValueError("available recalled prediction error requires event tick")
        if np.any(evidence_available & (evidence_ticks >= int(tick))):
            raise ValueError("recalled prediction error event must predate activation tick")
        error_start = subject_vm_recalled_prediction_error_feedback_start(
            storage.cfg.feedback_ingress
        )
        error_stop = error_start + SUBJECT_VM_MODULATION_FACT_WIDTH
        error_clip = float(storage.cfg.feedback_ingress.recalled_prediction_error_clip)
        for index in np.flatnonzero(evidence_available).tolist():
            values[index, error_start:error_stop] = np.clip(
                evidence_errors[index], -error_clip, error_clip
            ).astype(np.float32)
            selected[index] = True
            recalled_prediction_error_selected[index] = True
            recalled_prediction_error_event_ids[index] = requested_event_ids[index]
            recalled_prediction_error_event_ticks[index] = evidence_ticks[index]

    if subject_vm_candidate_residual_ingress_enabled(storage.cfg.feedback_ingress):
        residual_start = subject_vm_candidate_residual_feedback_start(
            storage.cfg.feedback_ingress
        )
        identity_enabled = subject_vm_candidate_residual_identity_ingress_enabled(
            storage.cfg.feedback_ingress
        )
        segment_width = subject_vm_candidate_residual_segment_width(
            storage.cfg.feedback_ingress
        )
        residual_stop = residual_start + segment_width
        residual_clip = float(storage.cfg.feedback_ingress.candidate_residual_clip)
        if candidate_residual_batch is not None:
            residual_rows = np.asarray(candidate_residual_batch.rows, dtype=np.int32)
            if (
                residual_rows.shape != normalized.shape
                or not np.array_equal(residual_rows, normalized)
            ):
                raise ValueError("candidate residual batch rows mismatch feedback rows")
            residual_values = np.asarray(
                candidate_residual_batch.feedback_values(), dtype=np.float32
            )
            expected_value_width = SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH + (
                SUBJECT_VM_FEEDBACK_ACTION_WIDTH if identity_enabled else 0
            )
            if residual_values.shape != (count, SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH):
                raise ValueError("candidate residual values shape mismatch")
            if not np.all(np.isfinite(residual_values)):
                raise ValueError("candidate residual values must be finite")
            action_one_hot = None
            if identity_enabled:
                # G3R self-provenance: one-hot over the batch's OWN emitted
                # action ids; never populated from any external label source.
                action_ids = np.asarray(candidate_residual_batch.action_ids, dtype=np.int16)
                if action_ids.shape != (count,):
                    raise ValueError("candidate residual action ids must align with rows")
                if np.any(action_ids < 0) or np.any(
                    action_ids >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH
                ):
                    raise ValueError("candidate residual action id outside the Action width")
                action_one_hot = np.zeros(
                    (count, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=np.float32
                )
                present_mask = np.asarray(candidate_residual_batch.present, dtype=bool)
                for index in np.flatnonzero(present_mask).tolist():
                    action_one_hot[index, int(action_ids[index])] = 1.0
            for index in np.flatnonzero(
                np.asarray(candidate_residual_batch.present, dtype=bool)
            ).tolist():
                clipped = np.clip(
                    residual_values[index], -residual_clip, residual_clip
                )
                clipped[0] = 1.0
                clipped[3] = residual_values[index, 3]
                row_values = np.zeros(segment_width, dtype=np.float32)
                row_values[:SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH] = clipped.astype(
                    np.float32
                )
                if action_one_hot is not None:
                    row_values[SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH:] = action_one_hot[
                        index
                    ]
                values[index, residual_start:residual_stop] = row_values

    return SubjectVMFeedbackIngressBatch(
        tick=int(tick),
        rows=normalized.copy(),
        selected=selected,
        event_ids=event_ids,
        event_ticks=event_ticks,
        action_ids=action_ids,
        prediction_error_selected=prediction_error_selected,
        recalled_prediction_error_selected=recalled_prediction_error_selected,
        recalled_prediction_error_event_ids=recalled_prediction_error_event_ids,
        recalled_prediction_error_event_ticks=recalled_prediction_error_event_ticks,
        values=values,
    )


__all__ = [
    "SubjectVMFeedbackIngressAccounting",
    "SubjectVMFeedbackIngressBatch",
    "SubjectVMFeedbackPhysicalCostBatch",
    "build_feedback_physical_cost_batch",
    "commit_latest_objective_feedback",
    "read_latest_objective_feedback",
]
