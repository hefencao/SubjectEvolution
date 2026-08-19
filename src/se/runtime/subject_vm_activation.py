"""Narrow Simulation adapter for Subject VM objective inputs and action outputs."""
from __future__ import annotations

from typing import TYPE_CHECKING
import time

import numpy as np

from ..backend import backend_from_array
from ..policy import Action, PolicyDecision
from ..subject_vm import SubjectVMRuntime, SubjectVMThoughtEventRecallRequest, build_objective_input_ports

if TYPE_CHECKING:
    from ..information import InformationObservation
    from .sim import Simulation


def initialize_subject_vm_runtime(
    simulation: "Simulation", active: np.ndarray
) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        simulation.cfg.subject_vm,
        entity_capacity=simulation.cfg.world.max_entities,
        active_rows=active,
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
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
    runtime.advance_interaction_event_reception(
        tick=simulation.tick,
        alive=simulation.entities.alive,
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
    )
    runtime.advance_thought_events(active, tick=simulation.tick)
    runtime.clear_recall_physical_cost_batch()
    if not runtime.has_expressed_graph(active):
        simulation._stage_subject_vm_activation_contribution_trace(None)
        return None
    runtime.require_execution_backend(
        simulation.execution_backend, requested_backend=simulation.requested_backend
    )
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
    )
    carried_recall_request = runtime.consume_carried_recall_request(
        rows=np.asarray(active, dtype=np.int32),
        entity_ids=simulation.entities.entity_id,
        subject_ids=simulation.entities.primary_subject_id,
        tick=int(simulation.tick),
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
    )
    executed_microsteps = 0
    initial_selection = getattr(runtime, "last_thought_event_recall_selection", None)
    initial_selected_event_ids = (
        ()
        if initial_selection is None
        else tuple(int(value) for value in np.asarray(initial_selection.event_ids, dtype=np.uint64).tolist())
    )
    selected_rows_by_step: list[int] = []
    selected_event_ids_by_step: list[tuple[int, ...]] = []
    requested_rows_by_step: list[int] = []
    internal_eligibility_write_steps = 0
    internal_feedback_plasticity_steps = 0
    stopped_no_request = False
    budget_exhausted = False
    if micro_cfg is not None and bool(micro_cfg.enabled):
        for step_index in range(int(micro_cfg.max_microsteps)):
            request = result.emitted_recall_request
            if request is None:
                stopped_no_request = True
                break
            normalized = request.normalized(
                row_count=int(np.asarray(active).size),
                token_width=int(runtime.cfg.trace.token_width),
            )
            requested_count = int(np.count_nonzero(normalized.requested))
            if requested_count == 0:
                stopped_no_request = True
                break
            requested_rows_by_step.append(requested_count)
            excluded = np.asarray(normalized.excluded_event_ids, dtype=np.uint64).copy()
            if bool(micro_cfg.exclude_previous_recalled_event):
                previous = getattr(runtime, "last_thought_event_recall_selection", None)
                if previous is not None:
                    selected = np.asarray(previous.selected, dtype=bool)
                    previous_ids = np.asarray(previous.event_ids, dtype=np.uint64)
                    excluded[selected] = previous_ids[selected]
            request = SubjectVMThoughtEventRecallRequest(
                query_schema=normalized.query_schema,
                request_source=f"{normalized.request_source}:microstep-{step_index + 1}",
                requested=normalized.requested.copy(),
                query_tokens=normalized.query_tokens.copy(),
                query_coordinate_mask=normalized.query_coordinate_mask.copy(),
                excluded_event_ids=excluded,
            ).normalized(
                row_count=int(np.asarray(active).size),
                token_width=int(runtime.cfg.trace.token_width),
            )
            runtime.discard_pending_activation_metadata()
            result = runtime.activate(
                rows=active,
                input_values=inputs,
                tick=simulation.tick,
                output_width=len(Action),
                contribution_trace_rows=contribution_rows,
                knowledge_response_observation=knowledge_observation,
                thought_event_recall_request=request,
                internal_microstep=True,
            )
            executed_microsteps += 1
            internal_eligibility_write_steps += int(result.eligibility_usage is not None)
            internal_feedback_plasticity_steps += int(result.feedback_plasticity is not None)
            selection = getattr(runtime, "last_thought_event_recall_selection", None)
            selected_rows_by_step.append(
                0 if selection is None else int(np.count_nonzero(selection.selected))
            )
            selected_event_ids_by_step.append(
                ()
                if selection is None
                else tuple(int(value) for value in np.asarray(selection.event_ids, dtype=np.uint64).tolist())
            )
        else:
            final_request = result.emitted_recall_request
            if final_request is not None:
                normalized_final = final_request.normalized(
                    row_count=int(np.asarray(active).size),
                    token_width=int(runtime.cfg.trace.token_width),
                )
                budget_exhausted = bool(np.any(normalized_final.requested))
    runtime.last_cognitive_microstep_trace = {
        "tick": int(simulation.tick),
        "enabled": bool(micro_cfg is not None and micro_cfg.enabled),
        "executed_microsteps": int(executed_microsteps),
        "initial_selected_event_ids": initial_selected_event_ids,
        "requested_rows_by_step": tuple(requested_rows_by_step),
        "selected_rows_by_step": tuple(selected_rows_by_step),
        "selected_event_ids_by_step": tuple(selected_event_ids_by_step),
        "internal_eligibility_write_steps": int(internal_eligibility_write_steps),
        "internal_feedback_plasticity_steps": int(internal_feedback_plasticity_steps),
        "stopped_no_request": bool(stopped_no_request),
        "budget_exhausted": bool(budget_exhausted),
        "wall_seconds": float(time.perf_counter() - started),
    }
    simulation._stage_subject_vm_activation_contribution_trace(
        result.contribution_trace
    )
    return result.action_potentials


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
) -> None:
    """Commit the already-sampled canonical Action into Subject VM eligibility."""
    runtime = simulation.subject_vm
    if not runtime.policy_decision_eligibility_enabled:
        return
    if decision.action_mask is None:
        raise RuntimeError(
            "sampled-policy Subject VM eligibility requires the ordinary Action mask"
        )
    logits = backend_from_array(decision.logits).to_numpy(decision.logits)
    action = backend_from_array(decision.action).to_numpy(decision.action)
    action_mask = backend_from_array(decision.action_mask).to_numpy(decision.action_mask)
    runtime.commit_policy_decision_eligibility(
        rows=np.asarray(active, dtype=np.int32),
        sampled_actions=np.asarray(action, dtype=np.int16),
        logits=np.asarray(logits, dtype=np.float32),
        action_mask=np.asarray(action_mask, dtype=bool),
        temperature=float(simulation.cfg.policy.temperature),
        tick=int(simulation.tick),
    )


__all__ = [
    "commit_subject_vm_prediction",
    "commit_subject_vm_policy_decision_eligibility",
    "initialize_subject_vm_runtime",
    "subject_vm_action_potentials",
]
