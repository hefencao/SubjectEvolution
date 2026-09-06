"""Host-authoritative staged reservation for SubjectVM epistemic readback.

This module is an execution helper, not a new cognition or memory owner. The
SubjectVM owns the graph projection, Knowledge owns receiver-local persistent
payloads, and Simulation remains the only entity-energy settlement authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..knowledge.epistemic_packet import TOKEN_WIDTH, quantize_thought_token
from ..knowledge.epistemic_readback import (
    EpistemicReadbackSelectionBatch,
    epistemic_readback_eligible_copy_counts,
    materialize_epistemic_readback_tokens,
    select_epistemic_readback_contents,
)
from ..subject_vm.config import SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH
from ..subject_vm.epistemic_readback import SubjectVMEpistemicReadbackPhysicalCostBatch
from ..subject_vm.ports import build_epistemic_input_ports


@dataclass(frozen=True)
class SubjectVMEpistemicReadbackTransition:
    rows: np.ndarray
    input_values: np.ndarray
    remaining_energy: np.ndarray
    exposed: np.ndarray
    selected_content_ids: np.ndarray
    eligible_copy_counts: np.ndarray
    projection_paid: np.ndarray
    search_paid: np.ndarray
    read_ingress_paid: np.ndarray
    cost_batch: SubjectVMEpistemicReadbackPhysicalCostBatch
    excluded_content_ids: tuple[frozenset[int], ...]
    selection: EpistemicReadbackSelectionBatch | None


def _validate_transition_inputs(
    rows: np.ndarray,
    input_values: np.ndarray,
    available_energy: np.ndarray,
    excluded_content_ids: tuple[frozenset[int], ...],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    normalized_rows = np.asarray(rows, dtype=np.int32)
    inputs = np.asarray(input_values, dtype=np.float32)
    energy = np.asarray(available_energy, dtype=np.float64)
    count = int(normalized_rows.size)
    if normalized_rows.ndim != 1 or np.unique(normalized_rows).size != count:
        raise ValueError("epistemic readback transition rows must be unique")
    if inputs.ndim != 2 or inputs.shape[0] != count:
        raise ValueError("epistemic readback transition input rows do not align")
    if inputs.shape[1] < SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH:
        raise ValueError("epistemic readback requires the existing25D ingress suffix")
    if energy.shape != (count,) or np.any(~np.isfinite(energy)) or np.any(energy < 0.0):
        raise ValueError("epistemic readback available energy is invalid")
    if len(excluded_content_ids) != count:
        raise ValueError("epistemic readback exclusion rows do not align")
    return normalized_rows, inputs, energy


def prepare_epistemic_readback_transition(
    simulation: Any,
    *,
    rows: np.ndarray,
    input_values: np.ndarray,
    available_energy: np.ndarray,
    excluded_content_ids: tuple[frozenset[int], ...],
) -> SubjectVMEpistemicReadbackTransition:
    """Reserve one remaining-transition readback and build the next activation input.

    Reservation is all-or-none per row and stage. Committed earlier stages are
    never refunded when a later stage fails. Payload materialization happens
    only after read+ingress reservation succeeds.
    """
    runtime = simulation.subject_vm
    normalized_rows, inputs, energy = _validate_transition_inputs(
        rows, input_values, available_energy, excluded_content_ids
    )
    count = int(normalized_rows.size)
    empty_cost = SubjectVMEpistemicReadbackPhysicalCostBatch.empty(
        int(simulation.tick), normalized_rows
    )
    if not runtime.epistemic_readback_enabled:
        return SubjectVMEpistemicReadbackTransition(
            rows=normalized_rows.copy(), input_values=inputs.copy(),
            remaining_energy=energy.copy(), exposed=np.zeros(count, dtype=bool),
            selected_content_ids=np.zeros(count, dtype=np.uint64),
            eligible_copy_counts=np.zeros(count, dtype=np.int64),
            projection_paid=np.zeros(count, dtype=bool),
            search_paid=np.zeros(count, dtype=bool),
            read_ingress_paid=np.zeros(count, dtype=bool), cost_batch=empty_cost,
            excluded_content_ids=tuple(excluded_content_ids), selection=None,
        )

    knowledge = simulation.knowledge
    store = getattr(knowledge, "epistemic_payload_store", None)
    if store is None:
        raise RuntimeError("epistemic readback requires the receiver-local payload store")
    cfg = runtime.cfg.epistemic_readback
    physical = cfg.physical_cost
    scale = float(physical.energy_per_cost_unit) if physical.enabled else 0.0

    projection = runtime.project_epistemic_query(normalized_rows)
    projection_energy = np.asarray(projection.physical_energy, dtype=np.float64)
    projection_paid = energy >= projection_energy
    remaining = energy.copy()
    remaining[projection_paid] -= projection_energy[projection_paid]
    projection_units = np.where(
        projection_paid, np.asarray(projection.projection_cost_units, dtype=np.int64), 0
    )

    query_nonzero = np.zeros(count, dtype=bool)
    for index in np.flatnonzero(projection_paid & projection.requested).tolist():
        query_nonzero[index] = bool(np.any(quantize_thought_token(projection.query_values[index])))
    request_visible = projection_paid & np.asarray(projection.requested, dtype=bool) & query_nonzero

    eligible_counts = np.zeros(count, dtype=np.int64)
    requested_positions = np.flatnonzero(request_visible)
    if requested_positions.size:
        eligible_counts[requested_positions] = epistemic_readback_eligible_copy_counts(
            knowledge.arena,
            store,
            holder_subject_ids=np.asarray(
                simulation.entities.primary_subject_id[normalized_rows[requested_positions]],
                dtype=np.uint64,
            ),
            tick=int(simulation.tick),
        )
    search_units_required = eligible_counts * int(
        physical.search_copy_cost_units if physical.enabled else 0
    )
    search_energy = search_units_required.astype(np.float64) * scale
    search_paid = request_visible & (remaining >= search_energy)
    remaining[search_paid] -= search_energy[search_paid]
    search_units = np.where(search_paid, search_units_required, 0)

    rank_request = search_paid.copy()
    selection = select_epistemic_readback_contents(
        knowledge.arena,
        store,
        rows=normalized_rows,
        holder_subject_ids=np.asarray(
            simulation.entities.primary_subject_id[normalized_rows], dtype=np.uint64
        ),
        tick=int(simulation.tick),
        query_values=np.asarray(projection.query_values, dtype=np.float32),
        requested=rank_request,
        similarity_threshold=float(cfg.similarity_threshold),
        excluded_content_ids=excluded_content_ids,
    )

    read_units_per_selected = (
        int(physical.read_base_cost_units)
        + TOKEN_WIDTH * int(physical.read_per_coordinate_cost_units)
        if physical.enabled
        else 0
    )
    ingress_units_per_selected = int(physical.ingress_cost_units) if physical.enabled else 0
    terminal_units = read_units_per_selected + ingress_units_per_selected
    terminal_energy = float(terminal_units) * scale
    selected = np.asarray(selection.selected, dtype=bool)
    read_ingress_paid = selected & (remaining >= terminal_energy)
    remaining[read_ingress_paid] -= terminal_energy
    read_units = read_ingress_paid.astype(np.int64) * int(read_units_per_selected)
    ingress_units = read_ingress_paid.astype(np.int64) * int(ingress_units_per_selected)

    exposed, tokens = materialize_epistemic_readback_tokens(
        store, selection, paid=read_ingress_paid
    )
    next_inputs = inputs.copy()
    if np.any(exposed):
        suffix = build_epistemic_input_ports(present=exposed, thought_tokens=tokens)
        next_inputs[exposed, -SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH:] = suffix[exposed]

    total_units = projection_units + search_units + read_units + ingress_units
    cost_batch = SubjectVMEpistemicReadbackPhysicalCostBatch(
        tick=int(simulation.tick), rows=normalized_rows.copy(),
        projection_cost_units=projection_units,
        search_cost_units=search_units,
        read_cost_units=read_units,
        ingress_cost_units=ingress_units,
        total_cost_units=total_units,
        energy_cost=total_units.astype(np.float64) * scale,
    ).normalized()
    if np.any(total_units):
        runtime.accumulate_epistemic_readback_physical_cost(cost_batch)
    runtime.epistemic_readback_accounting.selected_contents += int(np.count_nonzero(exposed))

    updated_exclusions = [set(values) for values in excluded_content_ids]
    selected_ids = np.asarray(selection.local_content_ids, dtype=np.uint64)
    for index in np.flatnonzero(exposed).tolist():
        updated_exclusions[index].add(int(selected_ids[index]))

    return SubjectVMEpistemicReadbackTransition(
        rows=normalized_rows.copy(), input_values=next_inputs,
        remaining_energy=remaining, exposed=exposed,
        selected_content_ids=selected_ids.copy(),
        eligible_copy_counts=eligible_counts,
        projection_paid=projection_paid, search_paid=search_paid,
        read_ingress_paid=read_ingress_paid, cost_batch=cost_batch,
        excluded_content_ids=tuple(frozenset(values) for values in updated_exclusions),
        selection=selection,
    )


__all__ = [
    "SubjectVMEpistemicReadbackTransition",
    "prepare_epistemic_readback_transition",
]
