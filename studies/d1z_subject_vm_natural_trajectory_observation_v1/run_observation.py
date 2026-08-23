"""Recording-only observation of naturally emitted Subject Graph trajectories.

This study-local runner deliberately starts from a finite, seed-derived graph
substrate instead of a founder-wired X/Y/A/B fixture.  The initializer samples
only role-neutral graph fields (expression, operator, phase, ports, gates and
edges); it never reads an experiment answer or assigns semantic entity roles.

The runner records candidate emissions, ordinary intent/settlement provenance,
bounded residual facts, ThoughtEvent recall and target changes after failures.
It does not select a target, rank a candidate, inject a Goal, or feed an
observer classification back to the SubjectVM.  The report is therefore
recording-only evidence: a hit is interesting, and a miss is an architecture
boundary observation, not a qualification failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

# ``run_observation.py`` lives two levels below the repository root:
# ``<repo>/studies/<study>/run_observation.py``.  Keeping this path local makes
# the study runnable from a clean checkout even when ``se`` is not installed
# editable in the active environment.
PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    SUBJECT_VM_REGION_NAMES,
    subject_vm_input_port_width,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG


TOKEN_WIDTH = 24
ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)
ENTITY_REFERENCE_PORTS = (0, 1, 2, 3, 4)
RELATION_REFERENCE_PORTS = (5,)


def subject_vm_config() -> SubjectVMConfig:
    """Build the smallest useful neutral observation substrate.

    Every feature is an existing, default-off, role-neutral owner.  No
    feature is configured with a semantic target, value, Goal, stop bit or
    solver rule.  The random initializer below is the only source of graph
    structure in this study.
    """

    activation = SubjectVMActivationConfig(
        schema=SUBJECT_VM_ACTIVATION_SCHEMA,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
        activation_clip=8.0,
        output_clip=8.0,
        entity_reference_capacity=len(ENTITY_REFERENCE_PORTS),
        relation_reference_capacity=len(RELATION_REFERENCE_PORTS),
        reference_retention_ticks=24,
        entity_reference_token_ports=ENTITY_REFERENCE_PORTS,
        relation_reference_token_ports=RELATION_REFERENCE_PORTS,
        candidate_action_token_ports=ACTION_PORTS,
        candidate_argument_token_ports=ARGUMENT_PORTS,
        # This is an ordinary fact route, not a selector.  It is enabled here
        # only to observe whether random emissions naturally expose a signed
        # pre-mask fact to the next activation.
        pre_mask_candidate_evaluation_enabled=True,
        emission_credit_capture_enabled=True,
        trajectory_recording_enabled=True,
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        enabled=True,
        min_age_ticks=1,
        max_ingress_paths=2,
        auto_ingest_selected_provenance=True,
        request_emission=SubjectVMRecallRequestEmissionConfig(
            enabled=True,
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
            query_token_ports=(20,),
        ),
        cognitive_microstep=SubjectVMCognitiveMicrostepConfig(
            schema=SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
            enabled=True,
            max_microsteps=2,
            exclude_previous_recalled_event=True,
        ),
    )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=tuple(
            SubjectVMRegionConfig(
                name=name,
                node_capacity=4,
                edge_capacity=4,
                update_period=1,
            )
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=activation,
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=TOKEN_WIDTH,
            token_clip=8.0,
            capacity_per_subject=12,
            retention_ticks=48,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.9,
            clip=8.0,
            max_age_ticks=24,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=4.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=1.0,
            step_scale=0.1,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=2.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=16.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            # E3/E4/E5 are retained controls but not part of this natural
            # observation path; no narrow carrier is consumed here.
            emission_carrier_consumption_enabled=False,
            emission_credit_binding_enabled=False,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=12,
            max_parent_count=2,
            retention_ticks=48,
            recall=recall,
        ),
    )


def _choose_distinct(rng: np.random.Generator, values: np.ndarray, count: int) -> np.ndarray:
    if count <= 0 or values.size == 0:
        return np.empty(0, dtype=np.int32)
    return np.asarray(
        rng.choice(values, size=min(int(count), int(values.size)), replace=False),
        dtype=np.int32,
    )


def randomize_graph_structure(
    runtime: Any,
    rows: np.ndarray,
    *,
    seed: int,
) -> str:
    """Install a deterministic finite random graph substrate and return a hash.

    The rule samples generic graph structure only.  It does not reserve any
    node for a named action, entity, resource, Goal or relation.  Port numbers
    are the existing ABI coordinates; their sampled use is intentionally
    recorded as structure, never decoded as a semantic label by this helper.
    """

    storage = runtime.storage
    if storage is None:
        raise ValueError("natural observation requires an enabled SubjectVM storage")
    normalized_rows = np.asarray(rows, dtype=np.int32)
    rng = np.random.default_rng(int(seed))
    # Derive the graph ingress width from the active schema.  The previous
    # literal covered legacy R2 only and silently left opt-in candidate-result
    # facts outside the random graph's input port distribution.
    input_width = int(subject_vm_input_port_width(storage.cfg.activation))
    feedback_width = 8 + 21 + 4
    node_capacity = int(storage.node_capacity)
    edge_capacity = int(storage.edge_capacity)
    trace_ports = np.arange(TOKEN_WIDTH, dtype=np.int16)
    input_ports = np.arange(input_width, dtype=np.int16)
    feedback_ports = np.arange(feedback_width, dtype=np.int16)
    structure_chunks: list[bytes] = []

    for row in normalized_rows.tolist():
        # Independent Bernoulli expression is the sole occupancy rule.  It
        # intentionally permits an empty graph; a zero-emission source is a
        # valid observation and is never repaired by the runner.
        expressed = rng.random(node_capacity) < 0.55
        node_indices = np.flatnonzero(expressed).astype(np.int32)
        storage.node_expressed[row] = expressed
        if node_indices.size:
            storage.node_operator_id[row, node_indices] = np.uint16(OP_LINEAR)
            storage.node_activation_period[row, node_indices] = rng.integers(
                1, 4, size=node_indices.size, dtype=np.uint16
            )
            storage.node_activation_phase[row, node_indices] = rng.integers(
                0, 4, size=node_indices.size, dtype=np.uint16
            )
            storage.node_bias[row, node_indices] = rng.normal(
                0.0, 0.35, size=node_indices.size
            ).astype(np.float32)
            input_selected = rng.random(node_indices.size) < 0.65
            if np.any(input_selected):
                selected_nodes = node_indices[input_selected]
                storage.node_input_port[row, selected_nodes] = rng.choice(
                    input_ports, size=selected_nodes.size, replace=True
                )
                storage.node_input_gate[row, selected_nodes] = rng.normal(
                    0.0, 0.7, size=selected_nodes.size
                ).astype(np.float32)

            trace_selected = rng.random(node_indices.size) < 0.70
            if np.any(trace_selected):
                selected_nodes = node_indices[trace_selected]
                storage.node_trace_port[row, selected_nodes] = rng.choice(
                    trace_ports, size=selected_nodes.size, replace=True
                )
                storage.node_trace_gate[row, selected_nodes] = rng.normal(
                    0.0, 0.8, size=selected_nodes.size
                ).astype(np.float32)

            output_selected = _choose_distinct(
                rng, node_indices, int(rng.integers(0, min(3, node_indices.size) + 1))
            )
            if output_selected.size:
                storage.node_output_port[row, output_selected] = rng.integers(
                    0, 8, size=output_selected.size, dtype=np.int16
                )
                storage.node_output_gate[row, output_selected] = rng.normal(
                    0.0, 0.8, size=output_selected.size
                ).astype(np.float32)

            recall_selected = _choose_distinct(
                rng, node_indices, int(rng.integers(0, min(1, node_indices.size) + 1))
            )
            if recall_selected.size:
                # The configured max_ingress_paths is two for the random
                # substrate; validation and the runtime retain boundedness.
                storage.node_recall_port[row, recall_selected] = rng.choice(
                    trace_ports, size=recall_selected.size, replace=True
                )
                storage.node_recall_gate[row, recall_selected] = rng.normal(
                    0.0, 0.8, size=recall_selected.size
                ).astype(np.float32)

            feedback_selected = _choose_distinct(
                rng, node_indices, int(rng.integers(0, min(2, node_indices.size) + 1))
            )
            if feedback_selected.size:
                storage.node_feedback_port[row, feedback_selected] = rng.choice(
                    feedback_ports, size=feedback_selected.size, replace=True
                )
                storage.node_feedback_gate[row, feedback_selected] = rng.normal(
                    0.0, 0.8, size=feedback_selected.size
                ).astype(np.float32)

            modulation_selected = _choose_distinct(
                rng, node_indices, int(rng.integers(0, min(3, node_indices.size) + 1))
            )
            if modulation_selected.size:
                storage.node_modulation_gate[row, modulation_selected] = rng.normal(
                    0.0, 0.8, size=modulation_selected.size
                ).astype(np.float32)

            eligibility_selected = _choose_distinct(
                rng, node_indices, int(rng.integers(0, min(3, node_indices.size) + 1))
            )
            if eligibility_selected.size:
                storage.node_plasticity_flags[row, eligibility_selected] |= np.uint8(
                    LOCAL_ELIGIBILITY_FLAG
                )
                storage.node_eligibility_gate[row, eligibility_selected] = rng.normal(
                    0.0, 0.8, size=eligibility_selected.size
                ).astype(np.float32)

        valid_pairs: list[tuple[int, int, int]] = []
        for source in node_indices.tolist():
            for target in node_indices.tolist():
                if source == target:
                    continue
                source_phase = int(storage.node_activation_phase[row, source])
                target_phase = int(storage.node_activation_phase[row, target])
                if source_phase < target_phase:
                    valid_pairs.append((source, target, 0))
                valid_pairs.append((source, target, 1))
        edge_count = int(rng.integers(0, min(edge_capacity, len(valid_pairs)) + 1))
        chosen_edges = (
            [valid_pairs[int(i)] for i in rng.choice(len(valid_pairs), edge_count, replace=False)]
            if edge_count
            else []
        )
        for edge_index, (source, target, delay) in enumerate(chosen_edges):
            storage.edge_expressed[row, edge_index] = True
            storage.edge_source[row, edge_index] = np.int32(source)
            storage.edge_target[row, edge_index] = np.int32(target)
            storage.edge_forward_gate[row, edge_index] = np.float32(
                rng.normal(0.0, 0.8)
            )
            storage.edge_delay[row, edge_index] = np.uint16(delay)
            storage.edge_bandwidth[row, edge_index] = np.float32(
                rng.uniform(0.5, 4.0)
            )
            storage.edge_phase_mask[row, edge_index] = np.uint8(ACTIVATION_PHASE_MASK)
            if rng.random() < 0.5:
                storage.plasticity_flags[row, edge_index] |= np.uint8(
                    LOCAL_ELIGIBILITY_FLAG
                )
                storage.edge_eligibility_gate[row, edge_index] = np.float32(
                    rng.normal(0.0, 0.8)
                )

        # Hash only the generated structural surface.  Dynamic state and
        # observer counters are intentionally excluded.
        structure_chunks.extend(
            [
                storage.node_expressed[row].tobytes(),
                storage.node_operator_id[row].tobytes(),
                storage.node_activation_period[row].tobytes(),
                storage.node_activation_phase[row].tobytes(),
                storage.node_input_port[row].tobytes(),
                storage.node_trace_port[row].tobytes(),
                storage.node_output_port[row].tobytes(),
                storage.node_recall_port[row].tobytes(),
                storage.node_feedback_port[row].tobytes(),
                storage.edge_expressed[row].tobytes(),
                storage.edge_source[row].tobytes(),
                storage.edge_target[row].tobytes(),
                storage.edge_delay[row].tobytes(),
            ]
        )

    storage.validate_internal()
    return hashlib.sha256(b"".join(structure_chunks)).hexdigest()


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, np.ndarray):
        return value.tolist()
    if hasattr(value, "item"):
        return value.item()
    if hasattr(value, "__dataclass_fields__"):
        return {key: _jsonable(val) for key, val in asdict(value).items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(val) for key, val in value.items()}
    return str(value)


def _event_rows(simulation: Simulation, tick: int) -> list[dict[str, Any]]:
    """Join trace events to the ordinary intent/candidate provenance.

    The join is observer-side only.  The trace arena intentionally stores
    subject-level event facts, while stable entity/argument/item sidecars live
    at the ordinary intent and candidate seams.  A missing or ambiguous join
    is represented by empty provenance; it is never reconstructed from a
    dense row, owner identity or tag co-occurrence.
    """

    runtime = simulation.subject_vm
    trace = runtime.trace_storage
    if trace is None:
        return []
    intents = simulation.last_intents
    intent_by_id: dict[int, int] = {}
    ambiguous_intents: set[int] = set()
    if intents is not None:
        for index, event_id in enumerate(
            np.asarray(intents.intent_id, dtype=np.uint64).tolist()
        ):
            key = int(event_id)
            if key in intent_by_id:
                ambiguous_intents.add(key)
            else:
                intent_by_id[key] = int(index)
        for key in ambiguous_intents:
            intent_by_id.pop(key, None)

    candidates = runtime.last_emitted_action_candidates
    candidate_by_intent: dict[int, int] = {}
    ambiguous_candidates: set[int] = set()
    if intents is not None and candidates is not None:
        normalized_candidates = candidates.normalized()
        intent_by_row = {
            int(row): index
            for index, row in enumerate(
                np.asarray(intents.carrier_index, dtype=np.int32).tolist()
            )
        }
        for candidate_index, row in enumerate(
            np.asarray(normalized_candidates.rows, dtype=np.int32).tolist()
        ):
            intent_index = intent_by_row.get(int(row))
            if intent_index is None:
                continue
            event_id = int(np.asarray(intents.intent_id, dtype=np.uint64)[intent_index])
            if event_id in ambiguous_candidates:
                continue
            if event_id in candidate_by_intent:
                candidate_by_intent.pop(event_id, None)
                ambiguous_candidates.add(event_id)
                continue
            candidate_by_intent[event_id] = int(candidate_index)

    def _intent_provenance(event_id: int) -> dict[str, Any]:
        if intents is None or event_id not in intent_by_id:
            return {
                "target_entity_id": 0,
                "target_entity_present_after_step": None,
                "argument_coordinates": None,
                "argument_values": None,
                "cognition_ordinal": None,
                "candidate_route": None,
                "candidate_action_id": None,
                "policy_intent_id": None,
                "objective_item_parent_id": 0,
            }
        index = int(intent_by_id[event_id])
        target_ids = getattr(intents, "target_entity_id", None)
        target_id = (
            0
            if target_ids is None
            else int(np.asarray(target_ids, dtype=np.uint64)[index])
        )
        target_entity_present_after_step: bool | None = None
        if target_id != 0:
            target_index = int(np.asarray(intents.target_index, dtype=np.int32)[index])
            target_entity_present_after_step = bool(
                0 <= target_index < simulation.entities.alive.size
                and bool(simulation.entities.alive[target_index])
                and int(simulation.entities.entity_id[target_index]) == target_id
            )
        coordinates = getattr(intents, "argument_coordinates", None)
        values = getattr(intents, "argument_values", None)
        ordinals = getattr(intents, "cognition_ordinal", None)
        routes = getattr(intents, "candidate_route", None)
        action_ids = getattr(intents, "candidate_action_id", None)
        policy_ids = getattr(intents, "policy_intent_id", None)
        result = {
            "target_entity_id": target_id,
            "target_entity_present_after_step": target_entity_present_after_step,
            "argument_coordinates": (
                None
                if coordinates is None
                else _jsonable(np.asarray(coordinates, dtype=np.int16)[index])
            ),
            "argument_values": (
                None
                if values is None
                else _jsonable(np.asarray(values, dtype=np.float32)[index])
            ),
            "cognition_ordinal": (
                None
                if ordinals is None
                else int(np.asarray(ordinals, dtype=np.int32)[index])
            ),
            "candidate_route": (
                None if routes is None else bool(np.asarray(routes, dtype=bool)[index])
            ),
            "candidate_action_id": (
                None
                if action_ids is None
                else int(np.asarray(action_ids, dtype=np.int16)[index])
            ),
            "policy_intent_id": (
                None
                if policy_ids is None
                else int(np.asarray(policy_ids, dtype=np.uint64)[index])
            ),
            "objective_item_parent_id": 0,
        }
        candidate_index = candidate_by_intent.get(event_id)
        if candidate_index is not None and candidates is not None:
            normalized = candidates.normalized()
            result["objective_item_parent_id"] = int(
                np.asarray(normalized.objective_item_parent_ids, dtype=np.uint64)[
                    candidate_index
                ]
            )
        return result

    result: list[dict[str, Any]] = []
    for row in np.flatnonzero(np.any(trace.event_valid, axis=1)).tolist():
        slots = np.flatnonzero(trace.event_valid[row] & (trace.event_tick[row] == int(tick)))
        for slot in slots.tolist():
            event_id = int(trace.event_id[row, slot])
            provenance = _intent_provenance(event_id)
            result.append(
                {
                    "row": int(row),
                    "event_id": event_id,
                    "intent_id": (
                        event_id if event_id in intent_by_id else None
                    ),
                    "entity_id": int(trace.entity_id[row, slot]),
                    # The production trace retains the subject-level target
                    # identity.  It does not persist the entity sidecar, so
                    # never relabel this field as target_entity_id or
                    # reconstruct an entity from the subject.
                    "target_subject_id": int(trace.target_subject_id[row, slot]),
                    "action_id": int(trace.action_id[row, slot]),
                    "success": bool(trace.success[row, slot]),
                    "objective_delta": _jsonable(trace.objective_delta[row, slot]),
                    **provenance,
                }
            )
    return result


def record_tick(simulation: Simulation) -> dict[str, Any]:
    """Capture one tick without modifying runtime state."""

    runtime = simulation.subject_vm
    candidates = runtime.last_emitted_action_candidates
    candidate_rows: list[dict[str, Any]] = []
    if candidates is not None:
        normalized = candidates.normalized()
        intent_by_row = {}
        if simulation.last_intents is not None:
            intent_by_row = {
                int(row): index
                for index, row in enumerate(
                    np.asarray(simulation.last_intents.carrier_index, dtype=np.int32).tolist()
                )
            }
        for index, row_value in enumerate(np.asarray(normalized.rows, dtype=np.int32).tolist()):
            intent_index = intent_by_row.get(int(row_value))
            route = False
            success = None
            failure_reason = None
            if intent_index is not None and simulation.last_intents is not None:
                route = bool(
                    simulation.last_intents.candidate_route is not None
                    and simulation.last_intents.candidate_route[intent_index]
                )
                if route and simulation.last_resolutions is not None:
                    success = bool(simulation.last_resolutions.success[intent_index])
                    failure_reason = int(simulation.last_resolutions.failure_reason[intent_index])
            target_id = int(normalized.entity_reference_entity_ids[index])
            target_entity_present_after_step: bool | None = None
            if route and target_id != 0 and intent_index is not None:
                target_index = int(simulation.last_intents.target_index[intent_index])
                target_entity_present_after_step = bool(
                    0 <= target_index < simulation.entities.alive.size
                    and bool(simulation.entities.alive[target_index])
                    and int(simulation.entities.entity_id[target_index]) == target_id
                )
            candidate_rows.append(
                {
                    "row": int(row_value),
                    "action_id": int(normalized.action_ids[index]),
                    "target_entity_id": target_id,
                    "target_entity_present_after_step": target_entity_present_after_step,
                    "entity_reference_slot": int(normalized.entity_reference_slots[index]),
                    "argument_coordinates": _jsonable(normalized.argument_coordinates[index]),
                    "argument_values": _jsonable(normalized.argument_values[index]),
                    "cognition_ordinal": int(normalized.cognition_ordinals[index]),
                    "objective_item_parent_id": int(
                        normalized.objective_item_parent_ids[index]
                    ),
                    "intent_id": (
                        None
                        if intent_index is None or simulation.last_intents is None
                        else int(simulation.last_intents.intent_id[intent_index])
                    ),
                    "policy_intent_id": (
                        None
                        if intent_index is None
                        or simulation.last_intents is None
                        or simulation.last_intents.policy_intent_id is None
                        else int(simulation.last_intents.policy_intent_id[intent_index])
                    ),
                    "candidate_action_id": (
                        None
                        if intent_index is None
                        or simulation.last_intents is None
                        or simulation.last_intents.candidate_action_id is None
                        else int(simulation.last_intents.candidate_action_id[intent_index])
                    ),
                    "ordinary_route": route,
                    "world_success": success,
                    "failure_reason": failure_reason,
                }
            )

    residual_rows: list[dict[str, Any]] = []
    residual = runtime.last_staged_candidate_residuals
    if residual is not None:
        normalized = residual.normalized()
        for index, row_value in enumerate(np.asarray(normalized.rows, dtype=np.int32).tolist()):
            if not bool(normalized.present[index]):
                continue
            residual_rows.append(
                {
                    "row": int(row_value),
                    "feasible": bool(normalized.feasible[index]),
                    "residual": float(normalized.residuals[index]),
                    "identity_bound": bool(normalized.identity_bound[index]),
                    "target_entity_id": int(normalized.entity_reference_entity_ids[index]),
                    "cognition_ordinal": int(normalized.cognition_ordinals[index]),
                    "action_id": int(normalized.action_ids[index]),
                    "argument_coordinates": _jsonable(normalized.argument_coordinates[index]),
                    "argument_values": _jsonable(normalized.argument_values[index]),
                    "objective_item_parent_id": int(
                        normalized.objective_item_parent_ids[index]
                    ),
                }
            )

    selection = runtime.last_thought_event_recall_selection
    selected = 0 if selection is None else int(np.count_nonzero(selection.selected))
    microstep_trace = runtime.last_cognitive_microstep_trace or {}
    return {
        "tick": int(simulation.tick),
        "active_count": int(np.count_nonzero(simulation.entities.alive)),
        "candidate_emissions": candidate_rows,
        "candidate_route_accounting": _jsonable(runtime.last_candidate_route_accounting),
        "pre_mask_residuals": residual_rows,
        "ordinary_intents": 0 if simulation.last_intents is None else int(simulation.last_intents.intent_id.size),
        "ordinary_successes": (
            0
            if simulation.last_resolutions is None
            else int(np.count_nonzero(simulation.last_resolutions.success))
        ),
        "ordinary_failures": (
            0
            if simulation.last_resolutions is None
            else int(np.count_nonzero(~simulation.last_resolutions.success))
        ),
        "selected_recall_count": selected,
        "selected_provenance_ingested": int(
            sum(microstep_trace.get("selected_provenance_ingested_by_step", ()))
        ),
        "operation_ordinals": _jsonable(microstep_trace.get("operation_ordinals_by_step", ())),
        # ``Simulation.step`` increments its public tick after committing the
        # current world event; the trace event therefore carries the prior
        # world tick.
        "objective_events": _event_rows(simulation, max(int(simulation.tick) - 1, 0)),
    }


def summarize_records(records: list[dict[str, Any]], *, seed: int, graph_hash: str) -> dict[str, Any]:
    """Produce observer counters; no semantic Goal/A/B classification occurs."""

    candidates = [
        candidate
        for record in records
        for candidate in record["candidate_emissions"]
    ]
    addressed = [candidate for candidate in candidates if candidate["target_entity_id"] != 0]
    residuals = [
        residual
        for record in records
        for residual in record["pre_mask_residuals"]
    ]
    negative_residuals = [residual for residual in residuals if residual["residual"] < 0.0]
    parented_candidates = [
        candidate
        for candidate in candidates
        if int(candidate.get("objective_item_parent_id", 0)) != 0
    ]
    parented_residuals = [
        residual
        for residual in residuals
        if int(residual.get("objective_item_parent_id", 0)) != 0
    ]
    event_provenance_joins = [
        event
        for record in records
        for event in record["objective_events"]
        if event.get("intent_id") is not None
    ]
    addressed_after_failure = 0
    last_by_row: dict[int, tuple[int, dict[str, Any]]] = {}
    # Candidates are grouped by tick so that two emissions from one cognitive
    # step cannot be mistaken for a later response to a failed target.
    for record in records:
        tick = int(record["tick"])
        for candidate in record["candidate_emissions"]:
            row = int(candidate["row"])
            prior_entry = last_by_row.get(row)
            prior_tick, prior = prior_entry if prior_entry is not None else (None, None)
            if (
                prior is not None
                and prior_tick is not None
                and tick > prior_tick
                and prior.get("ordinary_route") is True
                and prior.get("world_success") is False
                and prior.get("target_entity_id", 0) != 0
                and candidate.get("ordinary_route") is True
                and candidate["target_entity_id"] != 0
                and candidate["target_entity_id"] != prior.get("target_entity_id")
            ):
                addressed_after_failure += 1
            last_by_row[row] = (tick, candidate)
    return {
        "schema": "se-subject-vm-natural-trajectory-observation-v1",
        "recording_only": True,
        "seed": int(seed),
        "graph_initializer_sha256": graph_hash,
        "ticks_recorded": len(records),
        "candidate_emission_count": len(candidates),
        "addressed_candidate_emission_count": len(addressed),
        "pre_mask_residual_count": len(residuals),
        "negative_pre_mask_residual_count": len(negative_residuals),
        "candidate_parent_provenance_count": len(parented_candidates),
        "residual_parent_provenance_count": len(parented_residuals),
        "objective_event_intent_provenance_join_count": len(event_provenance_joins),
        "observer_provenance_join_schema": "subject-vm-natural-observer-provenance-v1",
        "ordinary_targeted_route_count": int(
            sum(bool(candidate["ordinary_route"]) and candidate["target_entity_id"] != 0 for candidate in candidates)
        ),
        "ordinary_targeted_success_count": int(
            sum(
                bool(candidate["ordinary_route"])
                and candidate["target_entity_id"] != 0
                and candidate["world_success"] is True
                for candidate in candidates
            )
        ),
        "ordinary_targeted_failure_count": int(
            sum(
                bool(candidate["ordinary_route"])
                and candidate["target_entity_id"] != 0
                and candidate["world_success"] is False
                for candidate in candidates
            )
        ),
        "addressed_target_change_after_failure_count": int(addressed_after_failure),
        "selected_recall_count": int(sum(record["selected_recall_count"] for record in records)),
        "selected_provenance_ingested_count": int(
            sum(record["selected_provenance_ingested"] for record in records)
        ),
        "objective_event_count": int(sum(len(record["objective_events"]) for record in records)),
        "goal_or_value_inference_performed": False,
        "observer_target_selection_performed": False,
        "natural_capability_qualification": False,
        "interpretation": (
            "自然轨迹 recording-only；计数只说明有限随机 substrate 的实际暴露，"
            "不把缺失、单步或局部命中解释为 Goal、solver、value、planning 或自然 X/Y→A→B 能力。"
        ),
    }


def run_observation(*, output_root: str | Path, seed: int, ticks: int) -> dict[str, Any]:
    if int(ticks) <= 0:
        raise ValueError("ticks must be positive")
    base = load_config("configs/mvp_small.json")
    subject = subject_vm_config()
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=24, max_entities=64),
        run=replace(
            base.run,
            seed=int(seed),
            ticks=int(ticks),
            metrics_period=max(int(ticks) + 1, 1),
            checkpoint_period=max(int(ticks) + 1, 1),
        ),
        subject_vm=subject,
    )
    validate_config(cfg)
    output = Path(output_root)
    output.mkdir(parents=True, exist_ok=True)
    simulation = Simulation(cfg, output / "run", backend="cpu")
    initial = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    graph_hash = randomize_graph_structure(simulation.subject_vm, initial, seed=int(seed))
    records: list[dict[str, Any]] = []
    for _ in range(int(ticks)):
        simulation.step()
        records.append(record_tick(simulation))
    report = summarize_records(records, seed=int(seed), graph_hash=graph_hash)
    report["parameters"] = {
        "ticks": int(ticks),
        "initial_entities": int(initial.size),
        "max_entities": int(cfg.world.max_entities),
        "graph_rule": "per-row seeded Bernoulli expression + uniform role-neutral ports/edges",
        "graph_node_capacity": int(simulation.subject_vm.storage.node_capacity),
        "graph_edge_capacity": int(simulation.subject_vm.storage.edge_capacity),
    }
    report["tick_records"] = records
    (output / "observation_report.json").write_text(
        json.dumps(_jsonable(report), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--ticks", type=int, default=64)
    args = parser.parse_args()
    print(
        json.dumps(
            run_observation(
                output_root=args.output_root,
                seed=int(args.seed),
                ticks=int(args.ticks),
            ),
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
