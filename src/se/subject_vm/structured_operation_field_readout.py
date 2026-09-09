"""Typed final-actuator field readout from one executed SubjectGraph state.

This module owns no Action semantics.  Callers supply row masks describing which
physical fields the already-sampled Action requires.  Stable entity IDs are
sidecars used only to canonicalize reference sampling and materialize identity;
they never enter descriptor scores.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from se.random_api import (
    RandomContext,
    Stream,
    categorical_from_logits_with_trace,
)

from .config import (
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH,
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH,
)
from .entity_relation_working_set import SubjectVMEntityRelationWorkingSetView
from .storage import SubjectVMStorage

_ENUM_START = 0
_REFERENCE_START = SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH
_SCALAR_INDEX = SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH - 1
_REFERENCE_DRAW_INDEX = 0
_ENUM_DRAW_INDEX = 1


@dataclass(frozen=True)
class SubjectVMStructuredOperationFieldReadoutBatch:
    tick: int
    rows: np.ndarray
    applied: np.ndarray
    reference_available: np.ndarray
    reference_option_count: np.ndarray
    target_slots: np.ndarray
    target_entity_ids: np.ndarray
    target_subject_ids: np.ndarray
    target_scores: np.ndarray
    target_probabilities: np.ndarray
    target_node_state_adjoint: np.ndarray
    enum_available: np.ndarray
    enum_option_count: np.ndarray
    argument_coordinates: np.ndarray
    argument_scores: np.ndarray
    argument_probabilities: np.ndarray
    argument_node_state_adjoint: np.ndarray
    scalar_values: np.ndarray
    scalar_clip_derivative: np.ndarray
    scalar_node_state_derivative: np.ndarray

    def normalized(self, *, node_capacity: int, reference_capacity: int) -> "SubjectVMStructuredOperationFieldReadoutBatch":
        n = int(np.asarray(self.rows).size)
        if np.asarray(self.rows).shape != (n,):
            raise ValueError("structured field rows must be one-dimensional")
        for name in (
            "applied",
            "reference_available",
            "reference_option_count",
            "enum_available",
            "enum_option_count",
        ):
            if np.asarray(getattr(self, name)).shape != (n,):
                raise ValueError(f"structured field {name} shape mismatch")
        if np.any(np.asarray(self.reference_option_count, dtype=np.int64) < 0) or np.any(
            np.asarray(self.enum_option_count, dtype=np.int64) < 0
        ):
            raise ValueError("structured field option counts must be non-negative")
        for name in ("target_slots", "argument_coordinates"):
            if np.asarray(getattr(self, name)).shape != (n,):
                raise ValueError(f"structured field {name} shape mismatch")
        for name in ("target_entity_ids", "target_subject_ids"):
            if np.asarray(getattr(self, name)).shape != (n,):
                raise ValueError(f"structured field {name} shape mismatch")
        if np.asarray(self.target_scores).shape != (n, reference_capacity):
            raise ValueError("structured target score shape mismatch")
        if np.asarray(self.target_probabilities).shape != (n, reference_capacity):
            raise ValueError("structured target probability shape mismatch")
        if np.asarray(self.argument_scores).shape != (
            n,
            SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH,
        ):
            raise ValueError("structured enum score shape mismatch")
        if np.asarray(self.argument_probabilities).shape != np.asarray(self.argument_scores).shape:
            raise ValueError("structured enum probability shape mismatch")
        for name in ("target_node_state_adjoint", "argument_node_state_adjoint", "scalar_node_state_derivative"):
            if np.asarray(getattr(self, name)).shape != (n, node_capacity):
                raise ValueError(f"structured field {name} shape mismatch")
        for name in ("scalar_values", "scalar_clip_derivative"):
            if np.asarray(getattr(self, name)).shape != (n,):
                raise ValueError(f"structured field {name} shape mismatch")
        for name in (
            "target_scores",
            "target_probabilities",
            "target_node_state_adjoint",
            "argument_scores",
            "argument_probabilities",
            "argument_node_state_adjoint",
            "scalar_values",
            "scalar_clip_derivative",
            "scalar_node_state_derivative",
        ):
            if np.any(~np.isfinite(np.asarray(getattr(self, name)))):
                raise ValueError(f"structured field {name} must be finite")
        return self


@dataclass
class SubjectVMStructuredOperationFieldReadoutAccounting:
    """Observer-only usage counters for later generic execution-cost review."""

    materialization_batches: int = 0
    rows_seen: int = 0
    applied_rows: int = 0
    reference_available_rows: int = 0
    reference_options_considered: int = 0
    enum_available_rows: int = 0
    enum_options_considered: int = 0
    scalar_projection_rows: int = 0

    def record(self, batch: SubjectVMStructuredOperationFieldReadoutBatch) -> None:
        self.materialization_batches += 1
        self.rows_seen += int(np.asarray(batch.rows).size)
        applied = np.asarray(batch.applied, dtype=bool)
        self.applied_rows += int(np.count_nonzero(applied))
        self.reference_available_rows += int(
            np.count_nonzero(np.asarray(batch.reference_available, dtype=bool))
        )
        self.reference_options_considered += int(
            np.sum(np.asarray(batch.reference_option_count, dtype=np.int64), dtype=np.int64)
        )
        self.enum_available_rows += int(
            np.count_nonzero(np.asarray(batch.enum_available, dtype=bool))
        )
        self.enum_options_considered += int(
            np.sum(np.asarray(batch.enum_option_count, dtype=np.int64), dtype=np.int64)
        )
        self.scalar_projection_rows += int(np.count_nonzero(applied))


def _query_from_current_graph(
    storage: SubjectVMStorage, rows: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    coeff = storage.node_structured_operation_field_readout_coeff[rows].astype(
        np.float64, copy=False
    )
    if coeff.shape[2] != SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH:
        raise ValueError("structured operation field readout coefficients are disabled")
    node_values = storage.node_state[rows, :, 0].astype(np.float64, copy=False)
    node_values = np.where(storage.node_expressed[rows], node_values, 0.0)
    query = np.einsum("bn,bnk->bk", node_values, coeff, optimize=True)
    return query, coeff


def _sample_reference(
    *,
    scores: np.ndarray,
    valid: np.ndarray,
    descriptors: np.ndarray,
    stable_ids: np.ndarray,
    subject_ids: np.ndarray,
    run_seed: int,
    tick: int,
    temperature: float,
    requested: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n, capacity = scores.shape
    selected_slots = np.full(n, -1, dtype=np.int16)
    probabilities = np.zeros((n, capacity), dtype=np.float64)
    grad_query = np.zeros(
        (n, SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH), dtype=np.float64
    )
    available = requested & valid.any(axis=1)
    active = np.flatnonzero(available)
    if active.size == 0:
        return selected_slots, probabilities, grad_query, available

    sentinel = np.iinfo(np.uint64).max
    sortable = np.where(valid[active], stable_ids[active], np.uint64(sentinel))
    order = np.argsort(sortable, axis=1, kind="stable")
    canonical_scores = np.take_along_axis(scores[active], order, axis=1)
    canonical_valid = np.take_along_axis(valid[active], order, axis=1)
    _, _, _, trace = categorical_from_logits_with_trace(
        RandomContext(
            run_seed=int(run_seed),
            tick=int(tick),
            phase=0,
            stream=Stream.SUBJECT_OPERATION_FIELD,
        ),
        subject_ids[active],
        canonical_scores,
        float(temperature),
        canonical_valid,
        draw_index=_REFERENCE_DRAW_INDEX,
    )
    canonical_choice = (
        (trace.cumulative_probabilities < trace.uniform_draw[:, None])
        .sum(axis=1)
        .astype(np.int64)
    )
    original_choice = order[np.arange(active.size), canonical_choice]
    selected_slots[active] = original_choice.astype(np.int16)
    canonical_probabilities = np.asarray(trace.probabilities, dtype=np.float64)
    for batch_index, row_index in enumerate(active.tolist()):
        probabilities[row_index, order[batch_index]] = canonical_probabilities[batch_index]
        chosen = int(original_choice[batch_index])
        expectation = np.einsum(
            "o,od->d",
            probabilities[row_index],
            descriptors[row_index],
            optimize=True,
        )
        grad_query[row_index] = (
            descriptors[row_index, chosen] - expectation
        ) / float(temperature)
    return selected_slots, probabilities, grad_query, available


def _sample_enum(
    *,
    scores: np.ndarray,
    valid: np.ndarray,
    subject_ids: np.ndarray,
    run_seed: int,
    tick: int,
    temperature: float,
    requested: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n, width = scores.shape
    selected = np.full(n, -1, dtype=np.int16)
    probabilities = np.zeros((n, width), dtype=np.float64)
    grad_logits = np.zeros((n, width), dtype=np.float64)
    valid = np.asarray(valid, dtype=bool)
    if valid.shape != scores.shape:
        raise ValueError("structured enum valid-mask shape mismatch")
    available = requested & valid.any(axis=1)
    active = np.flatnonzero(available)
    if active.size == 0:
        return selected, probabilities, grad_logits
    choice, _, _, trace = categorical_from_logits_with_trace(
        RandomContext(
            run_seed=int(run_seed),
            tick=int(tick),
            phase=0,
            stream=Stream.SUBJECT_OPERATION_FIELD,
        ),
        subject_ids[active],
        scores[active],
        float(temperature),
        valid[active],
        draw_index=_ENUM_DRAW_INDEX,
    )
    choice = np.asarray(choice, dtype=np.int16)
    selected[active] = choice
    probabilities[active] = np.asarray(trace.probabilities, dtype=np.float64)
    local_grad = -probabilities[active] / float(temperature)
    local_grad[np.arange(active.size), choice.astype(np.int64)] += 1.0 / float(
        temperature
    )
    grad_logits[active] = local_grad
    return selected, probabilities, grad_logits


def materialize_structured_operation_fields(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    working_set: SubjectVMEntityRelationWorkingSetView,
    requested: np.ndarray,
    enum_valid_mask: np.ndarray,
    subject_ids: np.ndarray,
    run_seed: int,
    tick: int,
    temperature: float,
) -> SubjectVMStructuredOperationFieldReadoutBatch:
    """Materialize typed fields once from the already-executed graph state."""

    normalized_rows = storage._rows(rows)
    requested = np.asarray(requested, dtype=bool)
    subject_ids = np.asarray(subject_ids, dtype=np.uint64)
    enum_valid_mask = np.asarray(enum_valid_mask, dtype=bool)
    if requested.shape != normalized_rows.shape or subject_ids.shape != normalized_rows.shape:
        raise ValueError("structured field row masks/subjects must align with rows")
    if enum_valid_mask.shape != (
        normalized_rows.size, SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH
    ):
        raise ValueError("structured field enum valid mask must align with rows/physical coordinates")
    if not np.isfinite(temperature) or float(temperature) <= 0.0:
        raise ValueError("structured field categorical temperature must be positive")
    view = working_set.normalized()
    if int(view.tick) != int(tick) or not np.array_equal(view.rows, normalized_rows):
        raise ValueError("structured field working-set view must match current rows/tick")
    if not np.array_equal(view.owner_subject_ids, subject_ids):
        raise ValueError("structured field subject identities must match working-set owners")

    query, coeff = _query_from_current_graph(storage, normalized_rows)
    descriptors = view.entity_reference_neural_values().astype(np.float64, copy=False)
    if descriptors.shape[2] != SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH:
        raise RuntimeError("structured reference descriptor width drifted")

    target_scores = np.einsum(
        "bod,bd->bo",
        descriptors,
        query[:, _REFERENCE_START:_SCALAR_INDEX],
        optimize=True,
    )
    reference_valid = (
        (view.entity_ids != 0)
        & (view.entity_ids != view.owner_entity_ids[:, None])
    )
    reference_option_count = np.where(
        requested, np.count_nonzero(reference_valid, axis=1), 0
    ).astype(np.uint16)
    target_slots, target_probabilities, target_grad_query, reference_available = (
        _sample_reference(
            scores=target_scores,
            valid=reference_valid,
            descriptors=descriptors,
            stable_ids=view.entity_ids,
            subject_ids=subject_ids,
            run_seed=run_seed,
            tick=tick,
            temperature=temperature,
            requested=requested,
        )
    )
    target_entity_ids = np.zeros(normalized_rows.size, dtype=np.uint64)
    target_subject_ids = np.zeros(normalized_rows.size, dtype=np.uint64)
    active_reference = np.flatnonzero(reference_available)
    if active_reference.size:
        target_entity_ids[active_reference] = view.entity_ids[
            active_reference, target_slots[active_reference]
        ]
        target_subject_ids[active_reference] = view.subject_ids[
            active_reference, target_slots[active_reference]
        ]
    reference_coeff = coeff[:, :, _REFERENCE_START:_SCALAR_INDEX]
    target_node_adjoint = np.einsum(
        "bnd,bd->bn", reference_coeff, target_grad_query, optimize=True
    )

    enum_option_count = np.where(
        requested, np.count_nonzero(enum_valid_mask, axis=1), 0
    ).astype(np.uint16)
    argument_scores = query[:, _ENUM_START:_REFERENCE_START].copy()
    argument_coordinates, argument_probabilities, argument_grad = _sample_enum(
        scores=argument_scores,
        valid=enum_valid_mask,
        subject_ids=subject_ids,
        run_seed=run_seed,
        tick=tick,
        temperature=temperature,
        requested=requested,
    )
    enum_coeff = coeff[:, :, _ENUM_START:_REFERENCE_START]
    argument_node_adjoint = np.einsum(
        "bnk,bk->bn", enum_coeff, argument_grad, optimize=True
    )

    raw_scalar = query[:, _SCALAR_INDEX]
    scalar_clip = float(storage.cfg.structured_operation_field_readout.scalar_clip)
    scalar_values = np.where(
        requested, np.clip(raw_scalar, -scalar_clip, scalar_clip), 0.0
    )
    scalar_clip_derivative = (
        requested & (np.abs(raw_scalar) < scalar_clip)
    ).astype(np.float64)
    scalar_node_derivative = (
        coeff[:, :, _SCALAR_INDEX] * scalar_clip_derivative[:, None]
    )

    batch = SubjectVMStructuredOperationFieldReadoutBatch(
        tick=int(tick),
        rows=normalized_rows.copy(),
        applied=requested.copy(),
        reference_available=reference_available,
        reference_option_count=reference_option_count,
        target_slots=target_slots,
        target_entity_ids=target_entity_ids,
        target_subject_ids=target_subject_ids,
        target_scores=target_scores.astype(np.float32),
        target_probabilities=target_probabilities.astype(np.float32),
        target_node_state_adjoint=target_node_adjoint.astype(np.float32),
        enum_available=(requested & enum_valid_mask.any(axis=1)),
        enum_option_count=enum_option_count,
        argument_coordinates=argument_coordinates,
        argument_scores=argument_scores.astype(np.float32),
        argument_probabilities=argument_probabilities.astype(np.float32),
        argument_node_state_adjoint=argument_node_adjoint.astype(np.float32),
        scalar_values=scalar_values.astype(np.float32),
        scalar_clip_derivative=scalar_clip_derivative.astype(np.float32),
        scalar_node_state_derivative=scalar_node_derivative.astype(np.float32),
    )
    return batch.normalized(
        node_capacity=storage.node_capacity,
        reference_capacity=view.entity_capacity,
    )


__all__ = [
    "SubjectVMStructuredOperationFieldReadoutAccounting",
    "SubjectVMStructuredOperationFieldReadoutBatch",
    "materialize_structured_operation_fields",
]
