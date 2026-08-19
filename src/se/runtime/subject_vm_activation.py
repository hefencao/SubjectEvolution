"""Narrow Simulation adapter for Subject VM objective inputs and action outputs."""
from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from ..backend import backend_from_array
from ..policy import Action, PolicyDecision
from ..subject_vm import SubjectVMRuntime, build_objective_input_ports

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
    result = runtime.activate(
        rows=active,
        input_values=inputs,
        tick=simulation.tick,
        output_width=len(Action),
        contribution_trace_rows=(
            simulation._subject_vm_activation_contribution_rows(active)
        ),
        knowledge_response_observation=(
            simulation.knowledge.observation
            if int(runtime.cfg.feedback_ingress.knowledge_response_slots) > 0
            else None
        ),
        thought_event_recall_request=carried_recall_request,
    )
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
