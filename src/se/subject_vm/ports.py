"""Approved objective input and action-potential output port adapters."""
from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from .config import (
    SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT,
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    SubjectVMActivationConfig,
    subject_vm_candidate_result_input_enabled,
    subject_vm_objective_item_input_enabled,
    subject_vm_objective_item_feedback_input_enabled,
    subject_vm_objective_item_parent_address_input_enabled,
    subject_vm_objective_item_candidate_context_input_enabled,
    subject_vm_objective_item_relation_context_input_enabled,
    subject_vm_objective_item_source_recall_match_input_enabled,
    subject_vm_objective_item_target_address_input_enabled,
    subject_vm_entity_relation_working_set_enabled,
    subject_vm_base_input_port_width,
    subject_vm_epistemic_ingress_enabled,
    subject_vm_input_port_width,
    SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH,
)

if TYPE_CHECKING:
    from .entity_relation_working_set import SubjectVMEntityRelationWorkingSetView

SUBJECT_VM_INPUT_PORTS = (
    "constant-one",
    "body-energy-ratio",
    "body-integrity",
    "body-fertility",
    "local-resource-ratio-0",
    "local-resource-ratio-1",
    "local-resource-ratio-2",
    "local-resource-ratio-3",
    "signal-0",
    "signal-1",
    "signal-2",
    "uncertainty-mean",
    "retained-policy-state-0",
    "retained-policy-state-1",
    "retained-policy-state-2",
    "retained-policy-state-3",
)
SUBJECT_VM_OUTPUT_PORTS = tuple(f"action-potential-{index}" for index in range(8))
SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES = (
    "epistemic-packet-present",
    *tuple(f"epistemic-thought-token-{index}" for index in range(SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH - 1)),
)
SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES = (
    "present",
    "observed-current",
    "objective-fact-present",
    "energy-ratio",
    "retained-reference",
    "staleness-fraction",
)
SUBJECT_VM_CANDIDATE_RESULT_FEATURE_NAMES = (
    "result-present",
    "result-feasible",
    "result-residual",
    "result-age-fraction",
)
SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_NAMES = (
    "item-present",
    "item-feasible",
    "item-residual",
    "item-age-fraction",
)
SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_NAMES = (
    "world-feedback-present",
    "world-feedback-success",
    "world-feedback-age-fraction",
)
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_NAMES = tuple(
    f"candidate-action-{action_id}"
    for action_id in range(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH)
)
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_NAMES = tuple(
    feature_name
    for argument_slot in range(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT)
    for feature_name in (
        *tuple(
            f"candidate-argument-{argument_slot}-coordinate-{coordinate}"
            for coordinate in range(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT)
        ),
        f"candidate-argument-{argument_slot}-value",
    )
)


def subject_vm_input_port_names(
    cfg: SubjectVMActivationConfig,
) -> tuple[str, ...]:
    """Return stable names for one configured objective ingress schema."""

    if not subject_vm_entity_relation_working_set_enabled(cfg):
        result = SUBJECT_VM_INPUT_PORTS
        if subject_vm_epistemic_ingress_enabled(cfg):
            result += SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES
        if len(result) != subject_vm_input_port_width(cfg):
            raise RuntimeError("subject_vm dynamic input port names drifted")
        return result
    if (
        len(SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES)
        != SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH
    ):
        raise RuntimeError("subject_vm entity reference feature names drifted")
    entity_capacity = int(cfg.entity_reference_capacity)
    entity_names = tuple(
        f"entity-reference-{slot}-{feature}"
        for slot in range(entity_capacity)
        for feature in SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES
    )
    relation_names: list[str] = []
    for slot in range(int(cfg.relation_reference_capacity)):
        relation_names.extend(
            (
                f"relation-reference-{slot}-present",
                f"relation-reference-{slot}-staleness-fraction",
            )
        )
        relation_names.extend(
            f"relation-reference-{slot}-source-slot-{entity_slot}"
            for entity_slot in range(entity_capacity)
        )
        relation_names.extend(
            f"relation-reference-{slot}-target-slot-{entity_slot}"
            for entity_slot in range(entity_capacity)
        )
    candidate_result_names: tuple[str, ...] = ()
    if subject_vm_candidate_result_input_enabled(cfg):
        if len(SUBJECT_VM_CANDIDATE_RESULT_FEATURE_NAMES) != SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH:
            raise RuntimeError("subject_vm candidate-result feature names drifted")
        candidate_result_names = tuple(
            f"entity-reference-{slot}-{feature}"
            for slot in range(entity_capacity)
            for feature in SUBJECT_VM_CANDIDATE_RESULT_FEATURE_NAMES
        )
    objective_item_names: tuple[str, ...] = ()
    if subject_vm_objective_item_input_enabled(cfg):
        if len(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_NAMES) != SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH:
            raise RuntimeError("subject_vm objective item feature names drifted")
        if len(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_NAMES) != (
            SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
        ) or len(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_NAMES) != (
            SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT
            * SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT
        ):
            raise RuntimeError("subject_vm candidate-context feature names drifted")
        objective_item_names_list: list[str] = []
        for slot in range(int(cfg.objective_item_capacity)):
            objective_item_names_list.extend(
                f"objective-item-{slot}-{feature}"
                for feature in SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_NAMES
            )
            if subject_vm_objective_item_feedback_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-{feature}"
                    for feature in SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_NAMES
                )
            if subject_vm_objective_item_target_address_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-target-reference-slot-{entity_slot}"
                    for entity_slot in range(entity_capacity)
                )
            if subject_vm_objective_item_parent_address_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-parent-reference-item-{parent_slot}"
                    for parent_slot in range(int(cfg.objective_item_capacity))
                )
            if subject_vm_objective_item_candidate_context_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-{feature}"
                    for feature in SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_NAMES
                )
                objective_item_names_list.extend(
                    f"objective-item-{slot}-{feature}"
                    for feature in SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_NAMES
                )
            if subject_vm_objective_item_relation_context_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-relation-reference-slot-{relation_slot}"
                    for relation_slot in range(int(cfg.relation_reference_capacity))
                )
            if subject_vm_objective_item_source_recall_match_input_enabled(cfg):
                objective_item_names_list.extend(
                    f"objective-item-{slot}-source-recall-position-{position}-match"
                    for position in range(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT)
                )
        objective_item_names = tuple(objective_item_names_list)
        if subject_vm_objective_item_feedback_input_enabled(cfg):
            if (
                len(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_NAMES)
                != SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
            ):
                raise RuntimeError("subject_vm objective item feedback feature names drifted")
    result = SUBJECT_VM_INPUT_PORTS + entity_names + tuple(relation_names) + candidate_result_names + objective_item_names
    if subject_vm_epistemic_ingress_enabled(cfg):
        result += SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES
    if len(result) != subject_vm_input_port_width(cfg):
        raise RuntimeError("subject_vm dynamic input port names drifted")
    return result


def build_objective_input_ports(
    *,
    energy: np.ndarray,
    max_energy: float,
    integrity: np.ndarray,
    fertility: np.ndarray,
    local_resources: np.ndarray,
    resource_capacity: tuple[float, float, float, float],
    signals: np.ndarray,
    uncertainty: np.ndarray,
    retained_policy_state: np.ndarray,
    activation_config: SubjectVMActivationConfig | None = None,
    entity_relation_working_set: "SubjectVMEntityRelationWorkingSetView | None" = None,
) -> np.ndarray:
    """Build objective ports plus an optional value-neutral structural view."""
    energy = np.asarray(energy, dtype=np.float32)
    integrity = np.asarray(integrity, dtype=np.float32)
    fertility = np.asarray(fertility, dtype=np.float32)
    local_resources = np.asarray(local_resources, dtype=np.float32)
    signals = np.asarray(signals, dtype=np.float32)
    uncertainty = np.asarray(uncertainty, dtype=np.float32)
    retained_policy_state = np.asarray(retained_policy_state, dtype=np.float32)
    count = energy.size
    expected = {
        "integrity": integrity.shape == (count,),
        "fertility": fertility.shape == (count,),
        "local_resources": local_resources.shape == (count, 4),
        "signals": signals.shape == (count, 3),
        "uncertainty": uncertainty.ndim == 2 and uncertainty.shape[0] == count,
        "retained_policy_state": retained_policy_state.shape == (count, 4),
    }
    invalid = [name for name, valid in expected.items() if not valid]
    if invalid:
        raise ValueError(f"subject_vm objective input shapes are invalid: {invalid}")
    capacities = np.asarray(resource_capacity, dtype=np.float32)
    if capacities.shape != (4,) or np.any(capacities <= 0.0):
        raise ValueError("subject_vm resource capacities must be four positive values")
    if max_energy <= 0.0:
        raise ValueError("subject_vm max_energy must be positive")

    base = np.empty((count, len(SUBJECT_VM_INPUT_PORTS)), dtype=np.float32)
    base[:, 0] = 1.0
    base[:, 1] = np.clip(energy / float(max_energy), 0.0, 1.5)
    base[:, 2] = np.clip(integrity, 0.0, 1.0)
    base[:, 3] = np.clip(fertility, 0.0, 2.0)
    base[:, 4:8] = np.clip(local_resources / capacities[None, :], 0.0, 1.5)
    base[:, 8:11] = signals
    base[:, 11] = uncertainty.mean(axis=1)
    base[:, 12:16] = retained_policy_state
    working_set_enabled = bool(
        activation_config is not None
        and subject_vm_entity_relation_working_set_enabled(activation_config)
    )
    if not working_set_enabled:
        if entity_relation_working_set is not None:
            raise ValueError(
                "legacy subject_vm inputs cannot consume an entity/relation working set"
            )
        result = base
    else:
        if entity_relation_working_set is None:
            raise ValueError(
                "entity/relation subject_vm inputs require a working-set view"
            )
        structural = np.asarray(
            entity_relation_working_set.neural_input_values(
                include_candidate_results=subject_vm_candidate_result_input_enabled(
                    activation_config
                )
            ),
            dtype=np.float32,
        )
        expected_width = subject_vm_base_input_port_width(activation_config) - len(
            SUBJECT_VM_INPUT_PORTS
        )
        if subject_vm_objective_item_input_enabled(activation_config):
            expected_width -= (
                int(activation_config.objective_item_capacity)
                * (
                    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
                    + (
                        SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
                        if subject_vm_objective_item_feedback_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        int(activation_config.entity_reference_capacity)
                        if subject_vm_objective_item_target_address_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        int(activation_config.objective_item_capacity)
                        if subject_vm_objective_item_parent_address_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
                        + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH
                        if subject_vm_objective_item_candidate_context_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        int(activation_config.relation_reference_capacity)
                        if subject_vm_objective_item_relation_context_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT
                        if subject_vm_objective_item_source_recall_match_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                )
            )
        if structural.shape != (count, expected_width):
            raise ValueError(
                "subject_vm entity/relation working-set neural width mismatch"
            )
        parts = [base, structural]
        if subject_vm_objective_item_input_enabled(activation_config):
            objective = np.asarray(
                entity_relation_working_set.neural_objective_item_values(
                    include_world_feedback=subject_vm_objective_item_feedback_input_enabled(
                        activation_config
                    ),
                    include_target_addresses=subject_vm_objective_item_target_address_input_enabled(
                        activation_config
                    ),
                    include_parent_addresses=subject_vm_objective_item_parent_address_input_enabled(
                        activation_config
                    ),
                    include_candidate_context=subject_vm_objective_item_candidate_context_input_enabled(
                        activation_config
                    ),
                    include_relation_context=subject_vm_objective_item_relation_context_input_enabled(
                        activation_config
                    ),
                ),
                dtype=np.float32,
            )
            if subject_vm_objective_item_source_recall_match_input_enabled(activation_config):
                capacity = int(activation_config.objective_item_capacity)
                if capacity <= 0 or objective.shape[1] % capacity != 0:
                    raise ValueError("subject_vm objective item source-recall base width mismatch")
                base_item_width = objective.shape[1] // capacity
                objective = np.concatenate(
                    (
                        objective.reshape(count, capacity, base_item_width),
                        np.zeros(
                            (count, capacity, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT),
                            dtype=np.float32,
                        ),
                    ),
                    axis=2,
                ).reshape(count, -1)
            expected_objective_width = int(activation_config.objective_item_capacity) * (
                SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
                + (
                    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
                    if subject_vm_objective_item_feedback_input_enabled(activation_config)
                    else 0
                )
                + (
                    int(activation_config.entity_reference_capacity)
                    if subject_vm_objective_item_target_address_input_enabled(
                        activation_config
                    )
                    else 0
                )
                + (
                    int(activation_config.objective_item_capacity)
                    if subject_vm_objective_item_parent_address_input_enabled(
                        activation_config
                    )
                    else 0
                )
                    + (
                        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
                        + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH
                    if subject_vm_objective_item_candidate_context_input_enabled(
                        activation_config
                    )
                        else 0
                    )
                    + (
                        int(activation_config.relation_reference_capacity)
                        if subject_vm_objective_item_relation_context_input_enabled(
                            activation_config
                        )
                        else 0
                    )
                    + (
                        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT
                        if subject_vm_objective_item_source_recall_match_input_enabled(
                            activation_config
                        )
                        else 0
                    )
            )
            if objective.shape != (count, expected_objective_width):
                raise ValueError("subject_vm objective item neural width mismatch")
            parts.append(objective)
        result = np.concatenate(tuple(parts), axis=1)
    if np.any(~np.isfinite(result)):
        raise ValueError("subject_vm objective input ports must be finite")
    return result


def build_epistemic_input_ports(
    *, present: np.ndarray, thought_tokens: np.ndarray
) -> np.ndarray:
    """Build one reusable presence+token block without identity/value semantics."""
    mask = np.asarray(present, dtype=bool)
    tokens = np.asarray(thought_tokens, dtype=np.float32)
    if mask.ndim != 1 or tokens.shape != (mask.size, SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH - 1):
        raise ValueError("subject_vm epistemic ingress requires one 24D token per row")
    if np.any(~np.isfinite(tokens)):
        raise ValueError("subject_vm epistemic ingress tokens must be finite")
    result = np.zeros((mask.size, SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH), dtype=np.float32)
    result[:, 0] = mask.astype(np.float32)
    if np.any(mask):
        result[mask, 1:] = tokens[mask]
    return result


def build_objective_item_source_recall_match_values(
    entity_relation_working_set: "SubjectVMEntityRelationWorkingSetView",
    selected_event_ids: np.ndarray,
) -> np.ndarray:
    """Return exact item-source × current-recall-position equality in logical item order."""

    view = entity_relation_working_set.normalized(
        allow_parent_address_fail_closed=True,
        allow_relation_address_fail_closed=True,
    )
    selected = np.asarray(selected_event_ids, dtype=np.uint64)
    expected_shape = (
        view.row_count,
        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT,
    )
    if selected.shape != expected_shape:
        raise ValueError(
            f"subject_vm source-recall selected-event shape must be {expected_shape}, got {selected.shape}"
        )
    capacity = int(view.objective_item_identity.shape[1])
    values = np.zeros(
        (view.row_count, capacity, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT),
        dtype=np.float32,
    )
    for batch_index in range(view.row_count):
        active = np.flatnonzero(view.objective_item_valid[batch_index])
        if active.size == 0:
            continue
        order = active[
            np.argsort(
                view.objective_item_emission_sequences[batch_index, active],
                kind="stable",
            )
        ]
        slots = order[:capacity]
        sources = np.asarray(
            view.objective_item_source_event_ids[batch_index, slots], dtype=np.uint64
        )
        recalled = selected[batch_index]
        values[batch_index, : slots.size] = (
            (sources[:, None] != 0)
            & (recalled[None, :] != 0)
            & (sources[:, None] == recalled[None, :])
        ).astype(np.float32)
    return values.reshape(view.row_count, -1)


def overlay_objective_item_source_recall_match_input(
    input_values: np.ndarray,
    *,
    activation_config: SubjectVMActivationConfig,
    entity_relation_working_set: "SubjectVMEntityRelationWorkingSetView",
    selected_event_ids: np.ndarray,
) -> np.ndarray:
    """Copy and overlay only the default-off activation-local source-recall match block."""

    values = np.asarray(input_values, dtype=np.float32)
    expected_shape = (entity_relation_working_set.row_count, subject_vm_input_port_width(activation_config))
    if values.shape != expected_shape:
        raise ValueError(
            f"subject_vm source-recall overlay input shape must be {expected_shape}, got {values.shape}"
        )
    if not subject_vm_objective_item_source_recall_match_input_enabled(activation_config):
        return values.copy()
    match_values = build_objective_item_source_recall_match_values(
        entity_relation_working_set, selected_event_ids
    )
    names = subject_vm_input_port_names(activation_config)
    match_indices = np.asarray(
        [index for index, name in enumerate(names) if "-source-recall-position-" in name],
        dtype=np.int64,
    )
    if match_indices.size != match_values.shape[1]:
        raise RuntimeError("subject_vm source-recall match port indexing drifted")
    result = values.copy()
    result[:, match_indices] = match_values
    return result


__all__ = [
    "SUBJECT_VM_INPUT_PORTS",
    "SUBJECT_VM_ENTITY_REFERENCE_FEATURE_NAMES",
    "SUBJECT_VM_CANDIDATE_RESULT_FEATURE_NAMES",
    "SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_NAMES",
    "SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_NAMES",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_NAMES",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_NAMES",
    "SUBJECT_VM_OUTPUT_PORTS",
    "SUBJECT_VM_EPISTEMIC_INPUT_PORT_NAMES",
    "build_objective_input_ports",
    "build_epistemic_input_ports",
    "build_objective_item_source_recall_match_values",
    "overlay_objective_item_source_recall_match_input",
    "subject_vm_input_port_names",
]
