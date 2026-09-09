"""Narrow Simulation adapter for Subject VM objective inputs and action outputs."""
from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING
import time

import numpy as np

from ..backend import backend_from_array
from ..policy import Action, PolicyDecision
from ..subjects.control import ControllerKind
from ..runtime.reproduction import reproduction_energy_requirement
from se.env.niches import RESOURCE_CHANNELS
from ..subject_vm import (
    SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SubjectVMRuntime,
    SubjectVMCandidateResidualBatch,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMCanonicalDecisionCausalAncestryPendingBatch,
    bind_canonical_decision_causal_ancestry,
    capture_canonical_decision_causal_ancestry,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    build_objective_input_ports,
    build_epistemic_input_ports,
    subject_vm_epistemic_ingress_enabled,
    subject_vm_candidate_result_input_enabled,
    subject_vm_objective_item_input_enabled,
    subject_vm_candidate_residual_ingress_enabled,
)
from ..subject_vm.activation_contribution import SubjectVMActivationContributionBatch
from .subject_vm_epistemic_readback import prepare_epistemic_readback_transition
from ..intents import ActionIntentBatch
from ..subject_vm.structured_operation_field_readout import (
    materialize_structured_operation_fields,
)

if TYPE_CHECKING:
    from ..information import InformationObservation
    from .sim import Simulation


def _extend_lifecycle_request_history(
    runtime: SubjectVMRuntime,
    request: SubjectVMThoughtEventRecallRequest,
    *,
    target_rows: np.ndarray,
    selection: object | None,
) -> SubjectVMThoughtEventRecallRequest:
    """Carry all selected event IDs into the next bounded cognition activation."""

    if not runtime.recall_evidence_lifecycle_enabled:
        return request
    normalized = request.normalized(
        row_count=int(np.asarray(target_rows).size),
        token_width=int(runtime.cfg.trace.token_width),
    )
    capacity = int(runtime.cfg.thought_event.recall.request_carry.exclusion_history_capacity)
    source_history = normalized.excluded_event_id_history
    if source_history is None or source_history.shape[1] == 0:
        history = np.zeros((int(np.asarray(target_rows).size), capacity), dtype=np.uint64)
    elif source_history.shape[1] == capacity:
        history = source_history.copy()
    else:
        raise RuntimeError("subject_vm cognition lifecycle exclusion history width drifted")
    if selection is not None:
        selection_rows = np.asarray(getattr(selection, "rows"), dtype=np.int32)
        index_by_row = {int(row): index for index, row in enumerate(selection_rows.tolist())}
        selected_ids = getattr(selection, "multi_event_ids", None)
        if selected_ids is None:
            selected_ids = np.asarray(getattr(selection, "event_ids"), dtype=np.uint64)[:, None]
        else:
            selected_ids = np.asarray(selected_ids, dtype=np.uint64)
        for index, row in enumerate(np.asarray(target_rows, dtype=np.int32).tolist()):
            source_index = index_by_row.get(int(row))
            if source_index is None:
                continue
            if bool(np.asarray(getattr(selection, "selected"), dtype=bool)[source_index]):
                runtime._append_lifecycle_history(
                    history[index : index + 1], selected_ids[source_index]
                )
    return SubjectVMThoughtEventRecallRequest(
        query_schema=normalized.query_schema,
        request_source=normalized.request_source,
        requested=normalized.requested.copy(),
        query_tokens=normalized.query_tokens.copy(),
        query_coordinate_mask=normalized.query_coordinate_mask.copy(),
        excluded_event_ids=normalized.excluded_event_ids.copy(),
        excluded_event_id_history=history,
        address_entity_ids=normalized.address_entity_ids.copy(),
        address_entity_subject_ids=normalized.address_entity_subject_ids.copy(),
        address_relation_event_ids=normalized.address_relation_event_ids.copy(),
        address_invalid=normalized.address_invalid.copy(),
    ).normalized(
        row_count=int(np.asarray(target_rows).size),
        token_width=int(runtime.cfg.trace.token_width),
    )


def initialize_subject_vm_runtime(
    simulation: "Simulation", active: np.ndarray
) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        simulation.cfg.subject_vm,
        entity_capacity=simulation.cfg.world.max_entities,
        active_rows=active,
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
        run_seed=int(simulation.cfg.run.seed),
    )
    runtime.require_execution_backend(
        simulation.execution_backend, requested_backend=simulation.requested_backend
    )
    return runtime


def subject_vm_action_potentials(
    simulation: "Simulation",
    active: np.ndarray,
    energy: np.ndarray,
    local_resources: np.ndarray,
    information: "InformationObservation",
) -> np.ndarray | None:
    """Return bounded potentials only when an expressed Stage-2 graph exists."""
    runtime = simulation.subject_vm
    # Candidate emissions and their E3 snapshots are one-tick ephemeral
    # context.  Clear the previous emission before probing the current graph;
    # otherwise a silent/no-graph tick could accidentally attach the prior
    # entity's parameterized proposal to the next ordinary policy intent.
    runtime.last_emitted_action_candidates = None
    runtime.last_emission_credit_snapshots = None
    runtime.last_structured_operation_field_readout_batch = None
    runtime.last_structured_operation_field_target_eligibility_batch = None
    runtime.last_structured_operation_field_argument_eligibility_batch = None
    runtime.last_structured_operation_field_working_set = None
    runtime.advance_interaction_event_reception(
        tick=simulation.tick,
        alive=simulation.entities.alive,
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
    )
    runtime.advance_thought_events(active, tick=simulation.tick)
    runtime.clear_recall_physical_cost_batch()
    if hasattr(runtime, "clear_epistemic_readback_physical_cost_batch"):
        runtime.clear_epistemic_readback_physical_cost_batch()
    if not runtime.has_expressed_graph(active):
        runtime.clear_staged_candidate_residuals()
        simulation._stage_subject_vm_activation_contribution_trace(None)
        return None
    runtime.require_execution_backend(
        simulation.execution_backend, requested_backend=simulation.requested_backend
    )
    entity_relation_working_set = None
    if bool(getattr(runtime, "entity_relation_working_set_enabled", False)):
        partner_entity_ids = getattr(information, "partner_entity_id", None)
        if partner_entity_ids is None:
            raise RuntimeError(
                "entity/relation Subject VM ingress requires stable partner identities"
            )
        max_energy = float(simulation.cfg.entities.max_energy)
        entity_relation_working_set = runtime.refresh_entity_relation_working_set(
            rows=np.asarray(active, dtype=np.int32),
            owner_entity_ids=np.asarray(
                simulation.entities.entity_id[active], dtype=np.uint64
            ),
            owner_subject_ids=np.asarray(
                simulation.entities.primary_subject_id[active], dtype=np.uint64
            ),
            owner_energy_ratio=np.clip(
                np.asarray(energy, dtype=np.float32) / max_energy, 0.0, 1.5
            ),
            observed_entity_ids=np.asarray(partner_entity_ids, dtype=np.uint64),
            observed_energy_ratio=np.clip(
                np.asarray(information.partner_energy, dtype=np.float32) / max_energy,
                0.0,
                1.5,
            ),
            observed_mask=np.asarray(information.partner_mask, dtype=bool),
            alive=simulation.entities.alive,
            world_entity_ids=simulation.entities.entity_id,
            world_subject_ids=simulation.entities.primary_subject_id,
            tick=int(simulation.tick),
        )
    activation_config = getattr(runtime.cfg, "activation", None)
    inputs = build_objective_input_ports(
        energy=energy,
        max_energy=simulation.cfg.entities.max_energy,
        integrity=simulation.entities.integrity[active],
        fertility=simulation.entities.fertility[active],
        local_resources=local_resources,
        resource_capacity=simulation.cfg.environment.resource_capacity,
        signals=(
            information.signals
            if information.subject_vm_signals is None
            else information.subject_vm_signals
        ),
        uncertainty=information.uncertainty,
        retained_policy_state=simulation.entities.memory[active],
        activation_config=activation_config,
        entity_relation_working_set=entity_relation_working_set,
    )
    if subject_vm_epistemic_ingress_enabled(activation_config):
        ingress = simulation.knowledge.epistemic_ingress
        if ingress is None:
            raise RuntimeError("SubjectVM epistemic ingress requires Knowledge packet state")
        present, external_tokens = ingress.values_for_rows(active)
        inputs = np.concatenate(
            (
                inputs,
                build_epistemic_input_ports(
                    present=present, thought_tokens=external_tokens
                ),
            ),
            axis=1,
        )
    carried_recall_request = runtime.consume_carried_recall_request(
        rows=np.asarray(active, dtype=np.int32),
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
        tick=int(simulation.tick),
        alive=simulation.entities.alive,
    )
    contribution_rows = simulation._subject_vm_activation_contribution_rows(active)
    knowledge_observation = (
        simulation.knowledge.observation
        if int(runtime.cfg.feedback_ingress.knowledge_response_slots) > 0
        else None
    )
    thought_event_cfg = getattr(runtime.cfg, "thought_event", None)
    recall_cfg = getattr(thought_event_cfg, "recall", None)
    micro_cfg = getattr(recall_cfg, "cognitive_microstep", None)
    started = time.perf_counter()
    result = runtime.activate(
        rows=active,
        input_values=inputs,
        tick=simulation.tick,
        output_width=len(Action),
        contribution_trace_rows=contribution_rows,
        knowledge_response_observation=knowledge_observation,
        thought_event_recall_request=carried_recall_request,
        entity_relation_working_set=entity_relation_working_set,
    )
    # Internal cognition activations are intentionally free of world-level
    # physical charges and feedback-plasticity writes.  Preserve the primary
    # world activation batches before any microstep can clear/overwrite the
    # runtime ``last_*`` settlement surface; Simulation settles these batches
    # only after the bounded cognition scheduler returns.  Cognition/recall/
    # policy traces are deliberately *not* restored here because their final
    # internal state belongs to the completed cognition sequence.
    world_settlement_batches = {
        name: (hasattr(runtime, name), getattr(runtime, name, None))
        for name in (
            "last_recall_physical_cost_batch",
            "last_topology_physical_cost_batch",
            "last_feedback_physical_cost_batch",
            "last_feedback_plasticity_batch",
        )
    }
    # Candidate evaluation is a normal objective-fact ingress for the next
    # activation.  Previously this was only staged after the entire
    # microstep loop, which meant ordered cognition could emit several
    # operations but none of the earlier candidate residuals could affect a
    # later activation in the same world boundary.  Keep the route neutral:
    # every emitted candidate is offered in graph emission order, while the
    # existing policy mask/sampler and world settlement remain authoritative.
    candidate_feedback_steps: list[dict[str, object]] = []
    epistemic_readback_exposed_rows_by_step: list[int] = []
    epistemic_readback_selected_content_ids_by_step: list[tuple[int, ...]] = []
    epistemic_readback_cost_units_by_step: list[tuple[int, int, int, int]] = []

    def expose_candidate_feedback(
        *,
        rows: np.ndarray | None = None,
        owner_energy: np.ndarray | None = None,
    ) -> None:
        candidates = runtime.last_emitted_action_candidates
        operation = getattr(runtime, "last_emitted_cognition_operation", None)
        if not bool(
            getattr(
                getattr(runtime.cfg, "activation", None),
                "pre_mask_candidate_evaluation_enabled",
                False,
            )
        ):
            # Item persistence is independent of the optional pre-mask
            # residual evaluation route.  Keep the generic no-Action carrier
            # alive when this narrow candidate-fact path is disabled.
            _record_objective_item_operations(
                simulation,
                operation=operation,
                evaluated=None,
                candidates=candidates,
            )
            return
        evaluated = _stage_pre_mask_candidate_residuals(
            simulation,
            active_rows=np.asarray(
                active if rows is None else rows, dtype=np.int32
            ),
            energy=np.asarray(
                energy if owner_energy is None else owner_energy, dtype=np.float32
            ),
            candidates=candidates,
            operation=operation,
        )
        if candidates is None:
            candidate_feedback_steps.append(
                {
                    "rows": (),
                    "action_ids": (),
                    "entity_reference_entity_ids": (),
                    "cognition_ordinals": (),
                    "feasible": (),
                    "residuals": (),
                }
            )
            return
        normalized_candidates = candidates.normalized()
        candidate_feedback_steps.append(
            {
                "rows": tuple(int(value) for value in normalized_candidates.rows.tolist()),
                "action_ids": tuple(
                    int(value) for value in normalized_candidates.action_ids.tolist()
                ),
                "entity_reference_entity_ids": tuple(
                    int(value)
                    for value in normalized_candidates.entity_reference_entity_ids.tolist()
                ),
                "cognition_ordinals": tuple(
                    int(value)
                    for value in normalized_candidates.cognition_ordinals.tolist()
                ),
                "feasible": ()
                if evaluated is None
                else tuple(bool(value) for value in evaluated.feasible.tolist()),
                "residuals": ()
                if evaluated is None
                else tuple(float(value) for value in evaluated.residuals.tolist()),
            }
        )

    expose_candidate_feedback()
    full_action_potentials = np.asarray(result.action_potentials, dtype=np.float32).copy()
    active_rows = np.asarray(active, dtype=np.int32)
    active_position = {int(row): index for index, row in enumerate(active_rows.tolist())}
    executed_microsteps = 0
    initial_selection = getattr(runtime, "last_thought_event_recall_selection", None)
    if initial_selection is not None and bool(np.any(initial_selection.selected)):
        ingest_selected_event_tags(
            runtime,
            rows=active_rows,
            selection=initial_selection,
            alive=simulation.entities.alive,
            world_entity_ids=simulation.entities.entity_id,
            world_subject_ids=simulation.entities.primary_subject_id,
            tick=int(simulation.tick),
        )
    initial_selected_event_ids = (
        ()
        if initial_selection is None
        else tuple(int(value) for value in np.asarray(initial_selection.event_ids, dtype=np.uint64).tolist())
    )
    selected_rows_by_step: list[int] = []
    selected_event_ids_by_step: list[tuple[int, ...]] = []
    selected_provenance_ingested_by_step: list[int] = []
    internal_thought_event_ids_by_step: list[tuple[int, ...]] = []
    requested_rows_by_step: list[int] = []
    executed_rows_by_step: list[int] = []
    emitted_operation_rows_by_step: list[int] = []
    operation_ordinals_by_step: list[int] = []
    internal_eligibility_write_steps = 0
    internal_feedback_plasticity_steps = 0
    stopped_no_request = False
    budget_exhausted = False

    def subset_contribution(
        batch: SubjectVMActivationContributionBatch | None, rows: np.ndarray
    ) -> SubjectVMActivationContributionBatch | None:
        if batch is None:
            return None
        wanted = np.asarray(rows, dtype=np.int32)
        index_by_row = {int(row): index for index, row in enumerate(np.asarray(batch.rows, dtype=np.int32).tolist())}
        indices = [index_by_row[int(row)] for row in wanted.tolist() if int(row) in index_by_row]
        if not indices:
            return None
        chosen_rows = np.asarray([batch.rows[index] for index in indices], dtype=np.int32)
        return SubjectVMActivationContributionBatch(
            tick=int(batch.tick), rows=chosen_rows.copy(),
            records=tuple(batch.records[index] for index in indices),
        )

    def merge_contributions(
        parts: list[SubjectVMActivationContributionBatch | None],
    ) -> SubjectVMActivationContributionBatch | None:
        present = [part for part in parts if part is not None]
        if not present:
            return None
        ticks = {int(part.tick) for part in present}
        if len(ticks) != 1:
            raise RuntimeError("subject_vm microstep contribution ticks differ")
        by_row: dict[int, dict[str, object]] = {}
        for part in present:
            for row, record in zip(part.rows.tolist(), part.records, strict=True):
                if int(row) in by_row:
                    raise RuntimeError("subject_vm microstep final contribution row is duplicated")
                by_row[int(row)] = record
        ordered_rows = [int(row) for row in active_rows.tolist() if int(row) in by_row]
        return SubjectVMActivationContributionBatch(
            tick=ticks.pop(), rows=np.asarray(ordered_rows, dtype=np.int32),
            records=tuple(by_row[row] for row in ordered_rows),
        )

    ordered_microstep = bool(
        micro_cfg is not None
        and micro_cfg.enabled
        and micro_cfg.schema == SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA
    )
    if ordered_microstep:
        current_rows = active_rows.copy()
        current_result = result
        current_contribution = result.contribution_trace
        current_pending = None
        epistemic_readback_energy = np.maximum(
            np.asarray(energy, dtype=np.float64), 0.0
        ).copy()
        epistemic_readback_exclusions = tuple(
            frozenset() for _ in range(int(current_rows.size))
        )
        for step_index in range(int(micro_cfg.max_microsteps)):
            expected_ordinal = step_index + 1
            operation = current_result.emitted_cognition_operation
            continuing_request = None
            emitted_count = 0
            if operation is not None:
                normalized_operation = operation.normalized(
                    row_count=int(current_rows.size),
                    token_width=int(runtime.cfg.trace.token_width),
                )
                if not np.array_equal(normalized_operation.rows, current_rows):
                    raise RuntimeError("subject_vm cognition operation rows drifted")
                if np.any(normalized_operation.cognition_ordinals != expected_ordinal):
                    raise RuntimeError("subject_vm cognition operation ordinal drifted")
                emitted_count = int(np.count_nonzero(normalized_operation.emitted))
                continuing_request = normalized_operation.as_recall_request(
                    include_structural_references=(
                        runtime.cfg.thought_event.recall.request_emission.schema
                        == SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA
                    )
                ).normalized(
                    row_count=int(current_rows.size),
                    token_width=int(runtime.cfg.trace.token_width),
                )
                excluded = np.asarray(
                    continuing_request.excluded_event_ids, dtype=np.uint64
                ).copy()
                if bool(micro_cfg.exclude_previous_recalled_event):
                    previous = getattr(runtime, "last_thought_event_recall_selection", None)
                    if previous is not None:
                        previous_selected = np.asarray(previous.selected, dtype=bool)
                        previous_ids = np.asarray(previous.event_ids, dtype=np.uint64)
                        excluded[previous_selected] = previous_ids[previous_selected]
                continuing_request = SubjectVMThoughtEventRecallRequest(
                    query_schema=continuing_request.query_schema,
                    request_source=(
                        f"{continuing_request.request_source}:ordinal-{expected_ordinal}"
                    ),
                    requested=continuing_request.requested.copy(),
                    query_tokens=continuing_request.query_tokens.copy(),
                    query_coordinate_mask=(
                        continuing_request.query_coordinate_mask.copy()
                    ),
                    excluded_event_ids=excluded,
                    excluded_event_id_history=(
                        None
                        if not runtime.recall_evidence_lifecycle_enabled
                        else continuing_request.excluded_event_id_history.copy()
                    ),
                    address_entity_ids=continuing_request.address_entity_ids.copy(),
                    address_entity_subject_ids=continuing_request.address_entity_subject_ids.copy(),
                    address_relation_event_ids=continuing_request.address_relation_event_ids.copy(),
                    address_invalid=continuing_request.address_invalid.copy(),
                ).normalized(
                    row_count=int(current_rows.size),
                    token_width=int(runtime.cfg.trace.token_width),
                )
                continuing_request = _extend_lifecycle_request_history(
                    runtime,
                    continuing_request,
                    target_rows=current_rows,
                    selection=getattr(runtime, "last_thought_event_recall_selection", None),
                )
            emitted_operation_rows_by_step.append(emitted_count)
            operation_ordinals_by_step.append(expected_ordinal)

            if current_pending is None:
                tokens = current_result.thought_tokens
                if tokens is not None and bool(np.any(tokens.emitted)):
                    current_pending = runtime.take_pending_activation_metadata()
                else:
                    runtime.discard_pending_activation_metadata()
            intermediate_ids = np.zeros(current_rows.size, dtype=np.uint64)
            if (
                current_pending is not None
                and bool(getattr(micro_cfg, "persist_intermediate_thought_events", False))
            ):
                intermediate_ids = runtime.commit_internal_thought_events(
                    current_pending,
                    tick=int(simulation.tick),
                    cognition_ordinal=expected_ordinal,
                )
            internal_thought_event_ids_by_step.append(
                tuple(int(value) for value in intermediate_ids.tolist())
            )

            next_input_values = np.asarray(inputs, dtype=np.float32)
            if bool(getattr(runtime, "epistemic_readback_enabled", False)):
                readback = prepare_epistemic_readback_transition(
                    simulation,
                    rows=current_rows,
                    input_values=next_input_values,
                    available_energy=epistemic_readback_energy,
                    excluded_content_ids=epistemic_readback_exclusions,
                )
                epistemic_readback_energy = readback.remaining_energy
                epistemic_readback_exclusions = readback.excluded_content_ids
                next_input_values = readback.input_values
                epistemic_readback_exposed_rows_by_step.append(
                    int(np.count_nonzero(readback.exposed))
                )
                epistemic_readback_selected_content_ids_by_step.append(
                    tuple(
                        int(value)
                        for value in np.asarray(
                            readback.selected_content_ids[readback.exposed], dtype=np.uint64
                        ).tolist()
                    )
                )
                epistemic_readback_cost_units_by_step.append(
                    (
                        int(np.sum(readback.cost_batch.projection_cost_units, dtype=np.int64)),
                        int(np.sum(readback.cost_batch.search_cost_units, dtype=np.int64)),
                        int(np.sum(readback.cost_batch.read_cost_units, dtype=np.int64)),
                        int(np.sum(readback.cost_batch.ingress_cost_units, dtype=np.int64)),
                    )
                )
            current_result = runtime.activate(
                rows=current_rows,
                input_values=next_input_values,
                tick=simulation.tick,
                output_width=len(Action),
                contribution_trace_rows=contribution_rows,
                knowledge_response_observation=knowledge_observation,
                thought_event_recall_request=continuing_request,
                entity_relation_working_set=entity_relation_working_set,
                internal_microstep=True,
                cognition_ordinal=expected_ordinal + 1,
            )
            expose_candidate_feedback()
            executed_microsteps += 1
            executed_rows_by_step.append(int(current_rows.size))
            full_action_potentials[:] = np.asarray(
                current_result.action_potentials, dtype=np.float32
            )
            internal_eligibility_write_steps += int(
                current_result.eligibility_usage is not None
            )
            internal_feedback_plasticity_steps += int(
                current_result.feedback_plasticity is not None
            )
            selection = getattr(runtime, "last_thought_event_recall_selection", None)
            selected_provenance_ingested_by_step.append(
                ingest_selected_event_tags(
                    runtime,
                    rows=current_rows,
                    selection=selection,
                    alive=simulation.entities.alive,
                    world_entity_ids=simulation.entities.entity_id,
                    world_subject_ids=simulation.entities.primary_subject_id,
                    tick=int(simulation.tick),
                )
                if selection is not None
                else 0
            )
            selected_rows_by_step.append(
                0 if selection is None else int(np.count_nonzero(selection.selected))
            )
            selected_event_ids_by_step.append(
                ()
                if selection is None
                else tuple(
                    int(value)
                    for value in np.asarray(selection.event_ids, dtype=np.uint64).tolist()
                )
            )
            current_contribution = current_result.contribution_trace
            current_pending = None
            tokens = current_result.thought_tokens
            if tokens is not None and bool(np.any(tokens.emitted)):
                current_pending = runtime.take_pending_activation_metadata()
                if bool(
                    getattr(micro_cfg, "persist_intermediate_thought_events", False)
                ):
                    current_pending = runtime.attach_previous_internal_event_ids(
                        current_pending, intermediate_ids
                    )

        budget_exhausted = executed_microsteps == int(micro_cfg.max_microsteps)
        if current_pending is not None:
            runtime.restore_pending_activation_metadata(current_pending)
        result_contribution = current_contribution
    elif micro_cfg is not None and bool(micro_cfg.enabled):
        current_rows = active_rows.copy()
        current_result = result
        current_contribution = result.contribution_trace
        final_pending_parts = []
        final_contribution_parts: list[SubjectVMActivationContributionBatch | None] = []
        current_pending = None
        for step_index in range(int(micro_cfg.max_microsteps)):
            request = current_result.emitted_recall_request
            if request is None:
                stopped_no_request = True
                if current_pending is not None:
                    final_pending_parts.append(current_pending)
                    final_contribution_parts.append(current_contribution)
                break
            normalized = request.normalized(
                row_count=int(current_rows.size),
                token_width=int(runtime.cfg.trace.token_width),
            )
            requested_positions = np.flatnonzero(normalized.requested).astype(np.int32, copy=False)
            requested_count = int(requested_positions.size)
            if requested_count == 0:
                stopped_no_request = True
                if current_pending is not None:
                    final_pending_parts.append(current_pending)
                    final_contribution_parts.append(current_contribution)
                break
            requested_rows_by_step.append(requested_count)
            if current_pending is None:
                current_pending = runtime.take_pending_activation_metadata()
            stopped_positions = np.flatnonzero(~normalized.requested).astype(np.int32, copy=False)
            if stopped_positions.size:
                stopped_rows = current_rows[stopped_positions]
                final_pending_parts.append(
                    runtime.subset_pending_activation_metadata(current_pending, stopped_rows)
                )
                final_contribution_parts.append(subset_contribution(current_contribution, stopped_rows))
            continuing_rows = current_rows[requested_positions]
            continuing_request = normalized.subset(requested_positions)
            excluded = np.asarray(continuing_request.excluded_event_ids, dtype=np.uint64).copy()
            if bool(micro_cfg.exclude_previous_recalled_event):
                previous = getattr(runtime, "last_thought_event_recall_selection", None)
                if previous is not None:
                    previous_selected = np.asarray(previous.selected, dtype=bool)[requested_positions]
                    previous_ids = np.asarray(previous.event_ids, dtype=np.uint64)[requested_positions]
                    excluded[previous_selected] = previous_ids[previous_selected]
            continuing_request = SubjectVMThoughtEventRecallRequest(
                query_schema=continuing_request.query_schema,
                request_source=f"{continuing_request.request_source}:microstep-{step_index + 1}",
                requested=continuing_request.requested.copy(),
                query_tokens=continuing_request.query_tokens.copy(),
                query_coordinate_mask=continuing_request.query_coordinate_mask.copy(),
                excluded_event_ids=excluded,
                excluded_event_id_history=(
                    None
                    if not runtime.recall_evidence_lifecycle_enabled
                    else continuing_request.excluded_event_id_history.copy()
                ),
                address_entity_ids=continuing_request.address_entity_ids.copy(),
                address_entity_subject_ids=continuing_request.address_entity_subject_ids.copy(),
                address_relation_event_ids=continuing_request.address_relation_event_ids.copy(),
                address_invalid=continuing_request.address_invalid.copy(),
            ).normalized(
                row_count=int(continuing_rows.size),
                token_width=int(runtime.cfg.trace.token_width),
            )
            continuing_request = _extend_lifecycle_request_history(
                runtime,
                continuing_request,
                target_rows=continuing_rows,
                selection=getattr(runtime, "last_thought_event_recall_selection", None),
            )
            continuing_pending = runtime.subset_pending_activation_metadata(
                current_pending, continuing_rows
            )
            intermediate_ids = np.zeros(continuing_rows.size, dtype=np.uint64)
            if bool(getattr(micro_cfg, "persist_intermediate_thought_events", False)):
                intermediate_ids = runtime.commit_internal_thought_events(
                    continuing_pending, tick=int(simulation.tick), cognition_ordinal=step_index + 1
                )
            internal_thought_event_ids_by_step.append(
                tuple(int(value) for value in intermediate_ids.tolist())
            )
            input_positions = np.asarray([active_position[int(row)] for row in continuing_rows.tolist()], dtype=np.int32)
            step_contribution_rows = None
            if contribution_rows is not None:
                contribution_set = set(np.asarray(contribution_rows, dtype=np.int32).tolist())
                selected = [int(row) for row in continuing_rows.tolist() if int(row) in contribution_set]
                if selected:
                    step_contribution_rows = np.asarray(selected, dtype=np.int32)
            current_result = runtime.activate(
                rows=continuing_rows,
                input_values=np.asarray(inputs, dtype=np.float32)[input_positions],
                tick=simulation.tick,
                output_width=len(Action),
                contribution_trace_rows=step_contribution_rows,
                knowledge_response_observation=knowledge_observation,
                thought_event_recall_request=continuing_request,
                entity_relation_working_set=entity_relation_working_set,
                internal_microstep=True,
            )
            expose_candidate_feedback(
                rows=continuing_rows,
                owner_energy=np.asarray(energy, dtype=np.float32)[input_positions],
            )
            executed_microsteps += 1
            executed_rows_by_step.append(int(continuing_rows.size))
            full_action_potentials[input_positions] = np.asarray(
                current_result.action_potentials, dtype=np.float32
            )
            internal_eligibility_write_steps += int(current_result.eligibility_usage is not None)
            internal_feedback_plasticity_steps += int(current_result.feedback_plasticity is not None)
            selection = getattr(runtime, "last_thought_event_recall_selection", None)
            selected_provenance_ingested_by_step.append(
                ingest_selected_event_tags(
                    runtime,
                    rows=current_rows,
                    selection=selection,
                    alive=simulation.entities.alive,
                    world_entity_ids=simulation.entities.entity_id,
                    world_subject_ids=simulation.entities.primary_subject_id,
                    tick=int(simulation.tick),
                )
                if selection is not None
                else 0
            )
            selected_rows_by_step.append(
                0 if selection is None else int(np.count_nonzero(selection.selected))
            )
            selected_event_ids_by_step.append(
                ()
                if selection is None
                else tuple(int(value) for value in np.asarray(selection.event_ids, dtype=np.uint64).tolist())
            )
            current_rows = continuing_rows
            current_contribution = current_result.contribution_trace
            current_pending = runtime.take_pending_activation_metadata()
            if bool(getattr(micro_cfg, "persist_intermediate_thought_events", False)):
                current_pending = runtime.attach_previous_internal_event_ids(
                    current_pending, intermediate_ids
                )
        else:
            final_request = current_result.emitted_recall_request
            if final_request is not None:
                normalized_final = final_request.normalized(
                    row_count=int(current_rows.size),
                    token_width=int(runtime.cfg.trace.token_width),
                )
                budget_exhausted = bool(np.any(normalized_final.requested))
            if current_pending is None:
                current_pending = runtime.take_pending_activation_metadata()
            final_pending_parts.append(current_pending)
            final_contribution_parts.append(current_contribution)
        if final_pending_parts:
            merged_pending = runtime.merge_pending_activation_metadata(
                final_pending_parts, row_order=active_rows
            )
            runtime.restore_pending_activation_metadata(merged_pending)
            result_contribution = merge_contributions(final_contribution_parts)
        else:
            # No row requested an internal step; preserve the ordinary activation
            # exactly, including its pending metadata and contribution trace.
            result_contribution = current_contribution
    else:
        result_contribution = result.contribution_trace

    runtime.last_cognitive_microstep_trace = {
        "tick": int(simulation.tick),
        "enabled": bool(micro_cfg is not None and micro_cfg.enabled),
        "executed_microsteps": int(executed_microsteps),
        "initial_selected_event_ids": initial_selected_event_ids,
        "requested_rows_by_step": tuple(requested_rows_by_step),
        "executed_rows_by_step": tuple(executed_rows_by_step),
        "extra_activation_row_count": int(sum(executed_rows_by_step)),
        "selected_rows_by_step": tuple(selected_rows_by_step),
        "selected_event_ids_by_step": tuple(selected_event_ids_by_step),
        "selected_provenance_ingested_by_step": tuple(
            selected_provenance_ingested_by_step
        ),
        "internal_thought_event_ids_by_step": tuple(internal_thought_event_ids_by_step),
        "internal_eligibility_write_steps": int(internal_eligibility_write_steps),
        "internal_feedback_plasticity_steps": int(internal_feedback_plasticity_steps),
        "stopped_no_request": bool(stopped_no_request),
        "budget_exhausted": bool(budget_exhausted),
        "wall_seconds": float(time.perf_counter() - started),
    }
    if ordered_microstep:
        runtime.last_cognitive_microstep_trace.update(
            {
                "schema": SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
                "emitted_operation_rows_by_step": tuple(
                    emitted_operation_rows_by_step
                ),
                "operation_ordinals_by_step": tuple(operation_ordinals_by_step),
                "termination_reason": "cognition_budget_exhausted",
                "world_boundary_yield": True,
                "candidate_feedback_steps": tuple(candidate_feedback_steps),
                "epistemic_readback_exposed_rows_by_step": tuple(
                    epistemic_readback_exposed_rows_by_step
                ),
                "epistemic_readback_selected_content_ids_by_step": tuple(
                    epistemic_readback_selected_content_ids_by_step
                ),
                "epistemic_readback_cost_units_by_step": tuple(
                    epistemic_readback_cost_units_by_step
                ),
            }
        )
    elif candidate_feedback_steps:
        runtime.last_cognitive_microstep_trace["candidate_feedback_steps"] = tuple(
            candidate_feedback_steps
        )
    for name, (present, batch) in world_settlement_batches.items():
        # Lightweight adapter test doubles historically did not expose every
        # runtime settlement field.  Preserve their interface while keeping
        # the complete SubjectVMRuntime world-batch ownership exact.
        if present or batch is not None:
            setattr(runtime, name, batch)
    if bool(getattr(runtime, "structured_operation_field_readout_enabled", False)):
        if entity_relation_working_set is None:
            raise RuntimeError("structured operation field readout requires working-set view")
        runtime.last_structured_operation_field_working_set = entity_relation_working_set
    simulation._stage_subject_vm_activation_contribution_trace(result_contribution)
    return full_action_potentials


def _stage_pre_mask_candidate_residuals(
    simulation: "Simulation",
    *,
    active_rows: np.ndarray,
    energy: np.ndarray,
    candidates,
    operation=None,
) -> SubjectVMCandidateResidualBatch | None:
    """Evaluate graph candidates against ordinary objective facts pre-mask.

    This route is deliberately read-only with respect to policy control.  It
    computes supply/demand facts for the emitted candidate, stages the same
    residual ABI already consumed by the Subject Graph, and leaves policy
    feasibility masking, sampling and world arbitration untouched.  The
    parameterized ``SHARE`` convention is role-neutral: a coordinate/value
    payload is a signed resource amount relative to the proposer (positive
    means the referenced target supplies the proposer; negative means the
    proposer supplies the target).  Coordinate zero is entity energy and
    coordinates one through ``RESOURCE_CHANNELS`` are raw-resource channels.
    """

    runtime = simulation.subject_vm
    candidates = runtime.last_emitted_action_candidates
    operation = getattr(runtime, "last_emitted_cognition_operation", None)
    if not subject_vm_candidate_residual_ingress_enabled(runtime.cfg.feedback_ingress):
        # Neutral cognition-item persistence is an owner/lifecycle route in
        # its own right.  It must not disappear merely because the optional
        # pre-mask residual ingress is disabled; otherwise a no-Action graph
        # operation would be addressable only in the narrow residual control.
        _record_objective_item_operations(
            simulation,
            operation=operation,
            evaluated=None,
            candidates=candidates,
        )
        return None
    if candidates is None:
        _record_objective_item_operations(
            simulation,
            operation=operation,
            evaluated=None,
            candidates=None,
        )
        return None
    normalized = candidates.normalized()
    if normalized.rows.size == 0:
        _record_objective_item_operations(
            simulation,
            operation=operation,
            evaluated=None,
            candidates=normalized,
        )
        return None
    active = np.asarray(active_rows, dtype=np.int32)
    owner_positions = {int(row): index for index, row in enumerate(active.tolist())}
    world_ids = np.asarray(simulation.entities.entity_id, dtype=np.uint64)
    alive = np.asarray(simulation.entities.alive, dtype=bool)
    target_ids = np.asarray(normalized.entity_reference_entity_ids, dtype=np.uint64)
    args = np.asarray(normalized.argument_coordinates, dtype=np.int16)
    values = np.asarray(normalized.argument_values, dtype=np.float32)
    actions = np.asarray(normalized.action_ids, dtype=np.int16)
    owner_energy = np.asarray(energy, dtype=np.float32)
    if owner_energy.shape != active.shape:
        raise ValueError("pre-mask candidate owner energy must align with active rows")
    requirements = np.asarray(
        reproduction_energy_requirement(
            simulation.entities.genotype[active], simulation.cfg
        ),
        dtype=np.float32,
    )
    resource_store = getattr(simulation.entities, "resource_store", None)
    if resource_store is None:
        resource_store = np.zeros((world_ids.size, RESOURCE_CHANNELS), dtype=np.float32)
    resource_store = np.asarray(resource_store, dtype=np.float32)

    supply = np.zeros(normalized.rows.size, dtype=np.float64)
    demand = np.zeros(normalized.rows.size, dtype=np.float64)
    for index, row_value in enumerate(np.asarray(normalized.rows, dtype=np.int32).tolist()):
        owner_position = owner_positions.get(int(row_value))
        if owner_position is None:
            # A candidate that outlived its activation row is not a fact for a
            # different entity.  Keep it infeasible and let the row-aligned
            # staging helper drop it if the active cohort has changed.
            supply[index] = 0.0
            demand[index] = 1.0
            continue
        action = int(actions[index])
        if action == int(Action.REPRODUCE):
            supply[index] = float(owner_energy[owner_position])
            demand[index] = float(requirements[owner_position])
            continue
        if action == int(Action.SIGNAL):
            supply[index] = float(owner_energy[owner_position])
            demand[index] = float(simulation.cfg.entities.signal_cost)
            continue
        if action != int(Action.SHARE):
            # Movement, harvest, rest and flee have no pre-mask scalar
            # resource requirement in the existing policy contract.  They
            # still receive an objective-feasible fact without a preference
            # or ranking interpretation.
            supply[index] = 1.0
            demand[index] = 0.0
            continue

        coordinate = -1
        value = 0.0
        for coordinate_value, argument_value in zip(args[index].tolist(), values[index].tolist(), strict=True):
            if coordinate_value >= 0:
                coordinate = int(coordinate_value)
                value = float(argument_value)
                break
        target_id = int(target_ids[index])
        if coordinate < 0:
            # Legacy owner -> target SHARE uses the existing fixed amount.
            supply[index] = float(owner_energy[owner_position])
            demand[index] = float(simulation.cfg.entities.share_amount)
            continue
        demand[index] = abs(value)
        target_matches = np.flatnonzero(world_ids == np.uint64(target_id)).astype(np.int32)
        if target_id == 0 or target_matches.size != 1 or not bool(alive[int(target_matches[0])]):
            supply[index] = 0.0
            demand[index] = max(demand[index], 1.0e-6)
            continue
        target_row = int(target_matches[0])
        source_row = target_row if value >= 0.0 else int(row_value)
        if coordinate == 0:
            supply[index] = float(simulation.entities.energy[source_row])
        elif (
            1 <= coordinate <= RESOURCE_CHANNELS
            and simulation.cfg.social.share_schema
            == "energy-and-raw-resource-need-balanced-v1"
        ):
            supply[index] = float(resource_store[source_row, coordinate - 1])
        else:
            # Unknown objective coordinate is an invalid parameterized fact,
            # not a permissive fallback to owner energy.
            supply[index] = 0.0
            demand[index] = max(demand[index], 1.0e-6)

    evaluated = runtime.evaluate_action_candidates(
        normalized,
        supply=supply,
        demand=demand,
    )
    # Preserve a graph-emitted target as a bounded, identity-only reference for
    # the next activation.  This does not choose a candidate: all rows are
    # offered in emission order and the existing working-set eviction policy
    # remains the only capacity rule.  The residual/feasibility facts continue
    # through the ordinary one-shot feedback ingress below.
    if bool(getattr(runtime, "entity_relation_working_set_enabled", False)):
        reference_rows: list[int] = []
        reference_targets: list[int] = []
        reference_subjects: list[int] = []
        world_subject_ids = np.asarray(
            simulation.entities.primary_subject_id, dtype=np.uint64
        )
        for index, row_value in enumerate(
            np.asarray(normalized.rows, dtype=np.int32).tolist()
        ):
            if int(row_value) not in owner_positions:
                continue
            target_id = int(target_ids[index])
            if target_id == 0:
                continue
            matches = np.flatnonzero(world_ids == np.uint64(target_id)).astype(np.int32)
            if matches.size != 1:
                continue
            target_row = int(matches[0])
            if not bool(alive[target_row]):
                continue
            owner_row = int(row_value)
            if target_row == owner_row:
                continue
            reference_rows.append(owner_row)
            reference_targets.append(target_id)
            reference_subjects.append(int(world_subject_ids[target_row]))
        if reference_rows:
            runtime.record_candidate_references(
                rows=np.asarray(reference_rows, dtype=np.int32),
                target_entity_ids=np.asarray(reference_targets, dtype=np.uint64),
                target_subject_ids=np.asarray(reference_subjects, dtype=np.uint64),
                present=np.ones(len(reference_rows), dtype=bool),
                alive=alive,
                world_entity_ids=world_ids,
                world_subject_ids=world_subject_ids,
                tick=int(simulation.tick),
            )
    if subject_vm_candidate_result_input_enabled(runtime.cfg.activation):
        # Persist the result beside the addressed entity slot.  The bounded
        # owner keeps one latest result per slot; it does not compare or rank
        # duplicate candidates and it never turns residual into utility.
        argument_width = SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH
        result_coordinates = np.full(
            (normalized.rows.size, argument_width), -1, dtype=np.int16
        )
        result_values = np.zeros(
            (normalized.rows.size, argument_width), dtype=np.float32
        )
        source_width = int(np.asarray(evaluated.argument_coordinates).shape[1])
        if source_width > argument_width:
            raise ValueError("candidate-result argument width exceeds bounded owner capacity")
        result_coordinates[:, :source_width] = np.asarray(
            evaluated.argument_coordinates, dtype=np.int16
        )
        result_values[:, :source_width] = np.asarray(
            evaluated.argument_values, dtype=np.float32
        )
        runtime.record_candidate_results(
            rows=np.asarray(evaluated.rows, dtype=np.int32),
            present=np.asarray(evaluated.present, dtype=bool),
            feasible=np.asarray(evaluated.feasible, dtype=bool),
            residuals=np.asarray(evaluated.residuals, dtype=np.float32),
            action_ids=np.asarray(evaluated.action_ids, dtype=np.int16),
            entity_reference_slots=np.asarray(
                evaluated.entity_reference_slots, dtype=np.int16
            ),
            entity_reference_entity_ids=np.asarray(
                evaluated.entity_reference_entity_ids, dtype=np.uint64
            ),
            argument_coordinates=result_coordinates,
            argument_values=result_values,
            cognition_ordinals=np.asarray(
                evaluated.cognition_ordinals, dtype=np.int32
            ),
            tick=int(simulation.tick),
        )
    _record_objective_item_operations(
        simulation,
        operation=operation,
        evaluated=evaluated,
        candidates=normalized,
    )
    runtime.stage_candidate_residuals_for_rows(active, evaluated)
    return evaluated


def _record_objective_item_operations(
    simulation: "Simulation",
    *,
    operation,
    evaluated: SubjectVMCandidateResidualBatch | None,
    candidates,
) -> None:
    """Persist candidate and no-Action operations through one owner call.

    The existing ObjectiveItem owner is the only persistence owner.  A graph
    operation with no unique Action candidate receives one neutral item when
    it is emitted and its structural references are valid; ambiguous Action
    emissions and invalid item continuations remain fail-closed.  Combining
    both paths before the owner call preserves graph emission order and avoids
    duplicate writes for a candidate row.
    """

    runtime = simulation.subject_vm
    activation_cfg = getattr(runtime.cfg, "activation", None)
    if activation_cfg is None or not subject_vm_objective_item_input_enabled(
        activation_cfg
    ):
        return
    if operation is None:
        return
    active_rows = np.asarray(operation.rows, dtype=np.int32)
    operation = operation.normalized(
        row_count=int(active_rows.size),
        token_width=int(np.asarray(operation.operation_tokens).shape[1]),
    )
    action_ports = np.asarray(activation_cfg.candidate_action_token_ports, dtype=np.int32)
    if action_ports.size == 0:
        return
    tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
    positive_action_counts = np.count_nonzero(
        tokens[:, action_ports] > 0.0, axis=1
    )
    invalid_item_refs = np.asarray(
        operation.objective_item_reference_invalid, dtype=bool
    )
    candidate = None if candidates is None else candidates.normalized()
    result = None if evaluated is None else evaluated.normalized()
    candidate_by_row = (
        {}
        if candidate is None
        else {
            int(row): index
            for index, row in enumerate(np.asarray(candidate.rows, dtype=np.int32).tolist())
        }
    )
    result_by_row = (
        {}
        if result is None
        else {
            int(row): index
            for index, row in enumerate(np.asarray(result.rows, dtype=np.int32).tolist())
        }
    )
    world_ids = np.asarray(simulation.entities.entity_id, dtype=np.uint64)
    world_subject_ids = np.asarray(
        simulation.entities.primary_subject_id, dtype=np.uint64
    )
    alive = np.asarray(simulation.entities.alive, dtype=bool)
    argument_width = SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH
    rows_out: list[int] = []
    parent_ids_out: list[int] = []
    target_ids_out: list[int] = []
    target_subjects_out: list[int] = []
    present_out: list[bool] = []
    feasible_out: list[bool] = []
    residuals_out: list[float] = []
    action_ids_out: list[int] = []
    argument_coordinates_out: list[np.ndarray] = []
    argument_values_out: list[np.ndarray] = []
    ordinals_out: list[int] = []
    relation_slots_out: list[int] = []
    relation_event_ids_out: list[int] = []

    def target_subject(target_id: int) -> int:
        if target_id == 0:
            return 0
        matches = np.flatnonzero(world_ids == np.uint64(target_id))
        if matches.size != 1:
            return 0
        return int(world_subject_ids[int(matches[0])])

    for operation_index, row_value in enumerate(active_rows.tolist()):
        if not bool(operation.emitted[operation_index]):
            continue
        row = int(row_value)
        result_index = result_by_row.get(row)
        if result_index is not None and result is not None:
            source_coordinates = np.asarray(
                result.argument_coordinates[result_index], dtype=np.int16
            )
            source_values = np.asarray(
                result.argument_values[result_index], dtype=np.float32
            )
            if source_coordinates.size > argument_width:
                raise ValueError(
                    "objective-item argument width exceeds bounded owner capacity"
                )
            coordinates = np.full(argument_width, -1, dtype=np.int16)
            values = np.zeros(argument_width, dtype=np.float32)
            coordinates[: source_coordinates.size] = source_coordinates
            values[: source_values.size] = source_values
            target_id = int(result.entity_reference_entity_ids[result_index])
            target_subject_id = target_subject(target_id)
            if target_id != 0 and target_subject_id == 0:
                # Keep stale/dead/remapped candidate addresses fail-closed;
                # never pass a half-paired target into the owner validator.
                continue
            rows_out.append(row)
            parent_ids_out.append(int(result.objective_item_parent_ids[result_index]))
            relation_slots_out.append(
                int(result.relation_reference_slots[result_index])
            )
            relation_event_ids_out.append(
                int(result.relation_reference_event_ids[result_index])
            )
            target_ids_out.append(target_id)
            target_subjects_out.append(target_subject_id)
            present_out.append(bool(result.present[result_index]))
            feasible_out.append(bool(result.feasible[result_index]))
            residuals_out.append(float(result.residuals[result_index]))
            action_ids_out.append(int(result.action_ids[result_index]))
            argument_coordinates_out.append(coordinates)
            argument_values_out.append(values)
            ordinals_out.append(int(result.cognition_ordinals[result_index]))
            continue

        # Only a genuinely Action-less emitted operation is a neutral item.
        # Ambiguous actions, stale item references and other dropped candidate
        # routes are not silently converted into a new item.
        if (
            int(positive_action_counts[operation_index]) != 0
            or bool(invalid_item_refs[operation_index])
            or row in candidate_by_row
        ):
            continue
        target_id = int(operation.entity_reference_entity_ids[operation_index])
        target_subject_id = int(
            operation.entity_reference_subject_ids[operation_index]
        )
        if (target_id == 0) != (target_subject_id == 0):
            # The owner validates target pairs atomically; an invalid pair is
            # an unaddressable structural reference, not a new item.
            continue
        rows_out.append(row)
        parent_ids_out.append(int(operation.objective_item_reference_ids[operation_index]))
        relation_slots_out.append(
            int(operation.relation_reference_slots[operation_index])
        )
        relation_event_ids_out.append(
            int(operation.relation_reference_event_ids[operation_index])
        )
        target_ids_out.append(target_id)
        target_subjects_out.append(target_subject_id)
        present_out.append(True)
        feasible_out.append(False)
        residuals_out.append(0.0)
        action_ids_out.append(-1)
        argument_coordinates_out.append(
            np.full(argument_width, -1, dtype=np.int16)
        )
        argument_values_out.append(np.zeros(argument_width, dtype=np.float32))
        ordinals_out.append(int(operation.cognition_ordinals[operation_index]))

    if not rows_out:
        return
    assigned_item_ids = runtime.record_objective_items(
        rows=np.asarray(rows_out, dtype=np.int32),
        item_ids=np.zeros(len(rows_out), dtype=np.uint64),
        parent_item_ids=np.asarray(parent_ids_out, dtype=np.uint64),
        item_kinds=np.zeros(len(rows_out), dtype=np.int16),
        target_entity_ids=np.asarray(target_ids_out, dtype=np.uint64),
        target_subject_ids=np.asarray(target_subjects_out, dtype=np.uint64),
        present=np.asarray(present_out, dtype=bool),
        feasible=np.asarray(feasible_out, dtype=bool),
        residuals=np.asarray(residuals_out, dtype=np.float32),
        action_ids=np.asarray(action_ids_out, dtype=np.int16),
        argument_coordinates=np.asarray(argument_coordinates_out, dtype=np.int16),
        argument_values=np.asarray(argument_values_out, dtype=np.float32),
        cognition_ordinals=np.asarray(ordinals_out, dtype=np.int32),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=world_subject_ids,
        tick=int(simulation.tick),
        relation_reference_slots=np.asarray(relation_slots_out, dtype=np.int16),
        relation_reference_event_ids=np.asarray(
            relation_event_ids_out, dtype=np.uint64
        ),
    )
    runtime.attach_pending_objective_item_ids(
        rows=np.asarray(rows_out, dtype=np.int32),
        item_ids=np.asarray(assigned_item_ids, dtype=np.uint64),
    )


def ingest_selected_event_tags(
    runtime,
    *,
    rows,
    selection,
    alive,
    world_entity_ids,
    world_subject_ids,
    tick,
) -> int:
    """Ingest selected event identities into the bounded working set.

    The selected event id is the only lookup key.  In particular, this must
    not use ``latest_slot``: a query may select an older event while a newer
    event is retained in the same arena row.  Every tagged identity and
    explicitly stored relation endpoint is passed through the existing
    lifecycle-checked seams and remains identity-only; no current energy/fact
    bit or relation endpoint is inferred.  The return value counts provenance
    references written.
    """

    recall_cfg = runtime.cfg.thought_event.recall if getattr(runtime.cfg, "thought_event", None) else None
    if recall_cfg is None or not bool(getattr(recall_cfg, "auto_ingest_selected_provenance", False)):
        return 0
    owner = getattr(runtime, "entity_relation_working_set_owner", None)
    if owner is None:
        return 0
    selected = np.asarray(selection.selected, dtype=bool)
    event_ids = np.asarray(selection.event_ids, dtype=np.uint64)
    selected_rows = np.asarray(rows, dtype=np.int32)
    if selected.shape != selected_rows.shape or event_ids.shape != selected_rows.shape:
        raise ValueError("selected event provenance rows must align")
    arena = runtime.thought_event_arena
    if arena is None:
        return 0
    written = 0
    world_entity_ids = np.asarray(world_entity_ids, dtype=np.uint64)
    world_subject_ids = np.asarray(world_subject_ids, dtype=np.uint64)
    alive_mask = np.asarray(alive, dtype=bool)
    if (
        world_entity_ids.ndim != 1
        or world_subject_ids.shape != world_entity_ids.shape
        or alive_mask.shape != world_entity_ids.shape
    ):
        raise ValueError("selected event provenance world identities must align")
    live_entity_ids = world_entity_ids[alive_mask]
    live_subject_ids = world_subject_ids[alive_mask]
    multi_ids = getattr(selection, "multi_event_ids", None)
    if multi_ids is not None:
        multi_ids = np.asarray(multi_ids, dtype=np.uint64)
        if multi_ids.ndim != 2 or multi_ids.shape[0] != selected_rows.size:
            raise ValueError("selected multi-event provenance shape mismatch")
    for index, row in enumerate(selected_rows.tolist()):
        if not bool(selected[index]):
            continue
        selected_event_ids = (
            multi_ids[index].tolist() if multi_ids is not None else [int(event_ids[index])]
        )
        for selected_event_id in selected_event_ids:
            event_id = int(selected_event_id)
            if event_id == 0:
                continue
            slot = arena.event_slot(int(row), event_id)
            if slot is None:
                continue
            tags = arena.event_entity_tags[row, slot]
            for value in tags.tolist():
                if value == 0:
                    continue
                subject = live_subject_ids[live_entity_ids == np.uint64(value)]
                if subject.size != 1:
                    continue
                owner.record_entity_references(
                    rows=np.asarray([row], dtype=np.int32),
                    entity_ids=np.asarray([value], dtype=np.uint64),
                    subject_ids=np.asarray([subject[0]], dtype=np.uint64),
                    present=np.asarray([True], dtype=bool),
                    alive=alive_mask,
                    world_entity_ids=world_entity_ids,
                    world_subject_ids=world_subject_ids,
                    tick=int(tick),
                )
                written += 1
            relation_reader = getattr(arena, "event_relation_provenance", None)
            if relation_reader is None:
                continue
            relation_provenance = relation_reader(int(row), event_id)
            if len(relation_provenance) == 4:
                relation_ids, relation_ticks, relation_sources, relation_targets = relation_provenance
                relation_source_subjects = np.zeros_like(np.asarray(relation_sources, dtype=np.uint64))
                relation_target_subjects = np.zeros_like(np.asarray(relation_targets, dtype=np.uint64))
            elif len(relation_provenance) == 6:
                (
                    relation_ids,
                    relation_ticks,
                    relation_sources,
                    relation_targets,
                    relation_source_subjects,
                    relation_target_subjects,
                ) = relation_provenance
            else:
                raise ValueError("selected event relation provenance arity mismatch")
            relation_ids = np.asarray(relation_ids, dtype=np.uint64)
            relation_ticks = np.asarray(relation_ticks, dtype=np.int64)
            relation_sources = np.asarray(relation_sources, dtype=np.uint64)
            relation_targets = np.asarray(relation_targets, dtype=np.uint64)
            relation_source_subjects = np.asarray(relation_source_subjects, dtype=np.uint64)
            relation_target_subjects = np.asarray(relation_target_subjects, dtype=np.uint64)
            if not (
                relation_ids.shape
                == relation_ticks.shape
                == relation_sources.shape
                == relation_targets.shape
                == relation_source_subjects.shape
                == relation_target_subjects.shape
            ):
                raise ValueError("selected event relation provenance shape mismatch")
            for relation_index in np.flatnonzero(relation_ids != 0).tolist():
                relation_id = int(relation_ids[relation_index])
                relation_tick = int(relation_ticks[relation_index])
                source_id = int(relation_sources[relation_index])
                target_id = int(relation_targets[relation_index])
                source_subject_id = int(relation_source_subjects[relation_index])
                target_subject_id = int(relation_target_subjects[relation_index])
                source_subject = live_subject_ids[live_entity_ids == np.uint64(source_id)]
                target_subject = live_subject_ids[live_entity_ids == np.uint64(target_id)]
                if (
                    source_subject_id == 0
                    or target_subject_id == 0
                    or source_subject.size != 1
                    or target_subject.size != 1
                    or int(source_subject[0]) != source_subject_id
                    or int(target_subject[0]) != target_subject_id
                ):
                    continue
                for endpoint_id, endpoint_subject in (
                    (source_id, int(source_subject[0])),
                    (target_id, int(target_subject[0])),
                ):
                    owner.record_entity_references(
                        rows=np.asarray([row], dtype=np.int32),
                        entity_ids=np.asarray([endpoint_id], dtype=np.uint64),
                        subject_ids=np.asarray([endpoint_subject], dtype=np.uint64),
                        present=np.asarray([True], dtype=bool),
                        alive=alive_mask,
                        world_entity_ids=world_entity_ids,
                        world_subject_ids=world_subject_ids,
                        tick=int(tick),
                    )
                try:
                    owner.record_relation_references(
                        rows=np.asarray([row], dtype=np.int32),
                        event_ids=np.asarray([relation_id], dtype=np.uint64),
                        event_ticks=np.asarray([relation_tick], dtype=np.int64),
                        source_entity_ids=np.asarray([source_id], dtype=np.uint64),
                        target_entity_ids=np.asarray([target_id], dtype=np.uint64),
                        present=np.asarray([True], dtype=bool),
                        tick=int(tick),
                    )
                except ValueError as error:
                    if "cannot be rebound" not in str(error):
                        raise
                    owner.accounting.relation_drops += 1
                    continue
                written += 1
    return written


def commit_subject_vm_prediction(
    simulation: "Simulation",
    active: np.ndarray,
    decision: PolicyDecision,
) -> None:
    """Commit the final ordinary canonical Action to the existing prediction owner.

    This seam runs after final policy/control arbitration and before world mutation.
    It only supplies Action identity when the configured predictor is already
    Action-conditioned; neutral PRED-P1 semantics remain Action-neutral.
    """
    runtime = simulation.subject_vm
    if not runtime.prediction_enabled:
        return
    sampled_actions = None
    if runtime.cfg.prediction.action_conditioning_enabled:
        action = backend_from_array(decision.action).to_numpy(decision.action)
        sampled_actions = np.asarray(action, dtype=np.int16)
    runtime.commit_prediction(
        np.asarray(active, dtype=np.int32),
        tick=int(simulation.tick),
        sampled_actions=sampled_actions,
    )


def commit_subject_vm_policy_decision_eligibility(
    simulation: "Simulation",
    active: np.ndarray,
    decision: PolicyDecision,
) -> SubjectVMCanonicalDecisionCausalAncestryPendingBatch | None:
    """Commit Action then typed categorical fields into one existing causal carrier."""
    runtime = simulation.subject_vm
    structured = runtime.structured_operation_field_readout_enabled
    if not runtime.policy_decision_eligibility_enabled:
        if structured:
            raise RuntimeError("structured field readout requires sampled-policy causal eligibility")
        return None
    if decision.action_mask is None:
        raise RuntimeError(
            "sampled-policy Subject VM eligibility requires the ordinary Action mask"
        )
    rows = np.asarray(active, dtype=np.int32)
    logits = backend_from_array(decision.logits).to_numpy(decision.logits)
    action = backend_from_array(decision.action).to_numpy(decision.action)
    action_mask = backend_from_array(decision.action_mask).to_numpy(decision.action_mask)
    sampled_actions = np.asarray(action, dtype=np.int16)
    capture = bool(runtime.cfg.canonical_decision_ancestry_carrier_enabled)
    if capture:
        if runtime.storage is None:
            raise RuntimeError("canonical decision ancestry carrier requires Subject VM storage")
        before_node = runtime.storage.node_policy_eligibility_value[rows].copy()
        before_node_fast = runtime.storage.node_policy_eligibility_fast_value[rows].copy()
        before_edge = runtime.storage.edge_policy_eligibility_value[rows].copy()
        before_edge_fast = runtime.storage.edge_policy_eligibility_fast_value[rows].copy()

    runtime.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=sampled_actions,
        logits=np.asarray(logits, dtype=np.float32),
        action_mask=np.asarray(action_mask, dtype=bool),
        temperature=float(simulation.cfg.policy.temperature),
        tick=int(simulation.tick),
        retain_causal_trace=structured,
    )

    if structured:
        if runtime.storage is None:
            raise RuntimeError("structured operation field readout requires Subject VM storage")
        view = runtime.last_structured_operation_field_working_set
        if view is None:
            raise RuntimeError("structured operation field readout requires graph-seen working set")
        requested = sampled_actions == int(Action.SHARE)
        enum_valid = np.zeros((rows.size, 5), dtype=bool)
        enum_valid[:, 0] = True
        if (
            simulation.cfg.social.share_schema
            == "energy-and-raw-resource-need-balanced-v1"
        ):
            enum_valid[:, :] = True
        field_batch = materialize_structured_operation_fields(
            runtime.storage,
            rows=rows,
            working_set=view,
            requested=requested,
            enum_valid_mask=enum_valid,
            subject_ids=runtime.storage.owner_subject_id[rows],
            run_seed=int(simulation.cfg.run.seed),
            tick=int(simulation.tick),
            temperature=float(simulation.cfg.policy.temperature),
        )
        runtime.last_structured_operation_field_readout_batch = field_batch
        runtime.structured_operation_field_readout_accounting.record(field_batch)
        runtime.last_structured_operation_field_target_eligibility_batch = (
            runtime.commit_policy_node_state_adjoint_eligibility(
                rows=rows,
                node_state_adjoint=field_batch.target_node_state_adjoint,
                tick=int(simulation.tick),
                consume_causal_trace=False,
            )
        )
        runtime.last_structured_operation_field_argument_eligibility_batch = (
            runtime.commit_policy_node_state_adjoint_eligibility(
                rows=rows,
                node_state_adjoint=field_batch.argument_node_state_adjoint,
                tick=int(simulation.tick),
                consume_causal_trace=True,
            )
        )
        runtime.last_structured_operation_field_working_set = None

    if not capture:
        return None
    assert runtime.storage is not None
    return capture_canonical_decision_causal_ancestry(
        tick=int(simulation.tick),
        rows=rows,
        owner_entity_ids=runtime.storage.owner_entity_id[rows],
        owner_subject_ids=runtime.storage.owner_subject_id[rows],
        sampled_actions=sampled_actions,
        before_node=before_node,
        after_node=runtime.storage.node_policy_eligibility_value[rows],
        before_node_fast=before_node_fast,
        after_node_fast=runtime.storage.node_policy_eligibility_fast_value[rows],
        before_edge=before_edge,
        after_edge=runtime.storage.edge_policy_eligibility_value[rows],
        before_edge_fast=before_edge_fast,
        after_edge_fast=runtime.storage.edge_policy_eligibility_fast_value[rows],
    )


def apply_subject_vm_structured_operation_fields_to_intents(
    simulation: "Simulation", intents: ActionIntentBatch
) -> ActionIntentBatch:
    """Override only SHARE final fields; legacy hypothetical candidates remain separate."""
    runtime = simulation.subject_vm
    if not runtime.structured_operation_field_readout_enabled:
        return intents
    batch = runtime.last_structured_operation_field_readout_batch
    if batch is None:
        raise RuntimeError("structured operation field readout batch is missing")
    rows = np.asarray(intents.carrier_index, dtype=np.int32)
    if not np.array_equal(np.asarray(batch.rows, dtype=np.int32), rows):
        raise RuntimeError("structured operation field rows do not match action intents")
    share = np.asarray(batch.applied, dtype=bool)
    if not np.array_equal(share, np.asarray(intents.action, dtype=np.int16) == int(Action.SHARE)):
        raise RuntimeError("structured operation field Action mask drifted")
    if not np.any(share):
        return intents

    count = rows.size
    target_index = np.asarray(intents.target_index, dtype=np.int32).copy()
    target_ids = (
        np.zeros(count, dtype=np.uint64)
        if intents.target_entity_id is None
        else np.asarray(intents.target_entity_id, dtype=np.uint64).copy()
    )
    target_index[share] = -1
    target_ids[share] = np.asarray(batch.target_entity_ids, dtype=np.uint64)[share]

    existing_coordinates = getattr(intents, "argument_coordinates", None)
    width = 1 if existing_coordinates is None else max(1, int(np.asarray(existing_coordinates).shape[1]))
    coordinates = np.full((count, width), -1, dtype=np.int16)
    values = np.zeros((count, width), dtype=np.float32)
    if existing_coordinates is not None:
        coordinates[:] = np.asarray(existing_coordinates, dtype=np.int16)
        if intents.argument_values is not None:
            values[:] = np.asarray(intents.argument_values, dtype=np.float32)
    coordinates[share] = -1
    values[share] = 0.0
    coordinates[share, 0] = np.asarray(batch.argument_coordinates, dtype=np.int16)[share]
    values[share, 0] = np.asarray(batch.scalar_values, dtype=np.float32)[share]

    def cleared_optional(value, *, fill):
        if value is None:
            return None
        out = np.asarray(value).copy()
        out[share] = fill
        return out

    return replace(
        intents,
        target_index=target_index,
        target_entity_id=target_ids,
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinal=cleared_optional(intents.cognition_ordinal, fill=0),
        candidate_action_id=cleared_optional(intents.candidate_action_id, fill=-1),
        candidate_route=cleared_optional(intents.candidate_route, fill=False),
        relation_reference_slots=cleared_optional(intents.relation_reference_slots, fill=-1),
        relation_reference_event_ids=cleared_optional(intents.relation_reference_event_ids, fill=0),
        relation_source_entity_ids=cleared_optional(intents.relation_source_entity_ids, fill=0),
        relation_target_entity_ids=cleared_optional(intents.relation_target_entity_ids, fill=0),
        relation_source_subject_ids=cleared_optional(intents.relation_source_subject_ids, fill=0),
        relation_target_subject_ids=cleared_optional(intents.relation_target_subject_ids, fill=0),
    )


def bind_subject_vm_canonical_decision_causal_ancestry(
    simulation: "Simulation",
    intents: object,
    pending: SubjectVMCanonicalDecisionCausalAncestryPendingBatch | None,
) -> None:
    """Bind step-local policy marks to exact post-arbitration canonical intent IDs."""
    runtime = simulation.subject_vm
    runtime.last_canonical_decision_causal_ancestry_batch = None
    if pending is None:
        return
    runtime.last_canonical_decision_causal_ancestry_batch = (
        bind_canonical_decision_causal_ancestry(
            pending, intents, body_controller_kind=int(ControllerKind.BODY)
        )
    )


__all__ = [
    "commit_subject_vm_prediction",
    "commit_subject_vm_policy_decision_eligibility",
    "bind_subject_vm_canonical_decision_causal_ancestry",
    "initialize_subject_vm_runtime",
    "subject_vm_action_potentials",
]
