from __future__ import annotations

from dataclasses import replace
import hashlib
from typing import Any, Callable

import numpy as np


def _entity_state_hash(sim: Any) -> str:
    h = hashlib.sha256()
    for name, value in sorted(vars(sim.entities).items()):
        if not isinstance(value, np.ndarray):
            continue
        arr = np.ascontiguousarray(value)
        h.update(name.encode())
        h.update(str(arr.dtype).encode())
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _pending_state(vm: Any) -> dict[str, bool]:
    return {
        "carried_recall": vm.carried_recall_request is not None,
        "staged_candidate_residuals": vm._staged_candidate_residuals is not None,
        "last_staged_candidate_residuals": vm.last_staged_candidate_residuals is not None,
        "staged_emission_carriers": vm._staged_emission_carriers is not None,
        "staged_emission_carrier_lifecycle": vm._staged_emission_carrier_lifecycle is not None,
    }


def _batch_other_rows_sha(batch: Any, donor_row: int) -> str | None:
    if batch is None:
        return None
    normalized = batch.normalized()
    keep = np.asarray(normalized.rows, dtype=np.int32) != int(donor_row)
    h = hashlib.sha256()
    for name in (
        "rows", "present", "feasible", "residuals", "identity_bound", "action_ids",
        "entity_reference_slots", "cognition_ordinals", "entity_reference_entity_ids",
        "argument_coordinates", "argument_values", "objective_item_parent_ids",
        "relation_reference_slots", "relation_reference_event_ids",
        "relation_source_entity_ids", "relation_target_entity_ids",
        "relation_source_subject_ids", "relation_target_subject_ids",
    ):
        arr = np.ascontiguousarray(getattr(normalized, name)[keep])
        h.update(name.encode())
        h.update(str(arr.dtype).encode())
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _candidate_row_is_neutral(batch: Any, donor_row: int) -> bool:
    if batch is None:
        return True
    normalized = batch.normalized()
    positions = np.flatnonzero(np.asarray(normalized.rows, dtype=np.int32) == int(donor_row))
    if positions.size == 0:
        return True
    if positions.size != 1:
        raise RuntimeError("candidate residual donor row is not unique")
    i = int(positions[0])
    return bool(
        not normalized.present[i]
        and not normalized.feasible[i]
        and float(normalized.residuals[i]) == 0.0
        and not normalized.identity_bound[i]
        and int(normalized.action_ids[i]) == 0
        and int(normalized.entity_reference_slots[i]) == -1
        and int(normalized.cognition_ordinals[i]) == 0
        and int(normalized.entity_reference_entity_ids[i]) == 0
        and np.all(np.asarray(normalized.argument_coordinates[i]) == -1)
        and np.all(np.asarray(normalized.argument_values[i]) == 0.0)
        and int(normalized.objective_item_parent_ids[i]) == 0
        and int(normalized.relation_reference_slots[i]) == -1
        and int(normalized.relation_reference_event_ids[i]) == 0
        and int(normalized.relation_source_entity_ids[i]) == 0
        and int(normalized.relation_target_entity_ids[i]) == 0
        and int(normalized.relation_source_subject_ids[i]) == 0
        and int(normalized.relation_target_subject_ids[i]) == 0
    )


def _neutralize_candidate_row(batch: Any, donor_row: int) -> Any:
    if batch is None:
        return None
    normalized = batch.normalized()
    positions = np.flatnonzero(np.asarray(normalized.rows, dtype=np.int32) == int(donor_row))
    if positions.size == 0:
        return normalized
    if positions.size != 1:
        raise RuntimeError("candidate residual donor row is not unique")
    i = int(positions[0])

    def copied(name: str) -> np.ndarray:
        return np.asarray(getattr(normalized, name)).copy()

    present = copied("present"); present[i] = False
    feasible = copied("feasible"); feasible[i] = False
    residuals = copied("residuals"); residuals[i] = np.float32(0.0)
    identity_bound = copied("identity_bound"); identity_bound[i] = False
    action_ids = copied("action_ids"); action_ids[i] = np.int16(0)
    entity_slots = copied("entity_reference_slots"); entity_slots[i] = np.int16(-1)
    ordinals = copied("cognition_ordinals"); ordinals[i] = np.int32(0)
    entity_ids = copied("entity_reference_entity_ids"); entity_ids[i] = np.uint64(0)
    argument_coordinates = copied("argument_coordinates"); argument_coordinates[i] = np.int16(-1)
    argument_values = copied("argument_values"); argument_values[i] = np.float32(0.0)
    parents = copied("objective_item_parent_ids"); parents[i] = np.uint64(0)
    relation_slots = copied("relation_reference_slots"); relation_slots[i] = np.int16(-1)
    relation_event_ids = copied("relation_reference_event_ids"); relation_event_ids[i] = np.uint64(0)
    relation_sources = copied("relation_source_entity_ids"); relation_sources[i] = np.uint64(0)
    relation_targets = copied("relation_target_entity_ids"); relation_targets[i] = np.uint64(0)
    relation_source_subjects = copied("relation_source_subject_ids"); relation_source_subjects[i] = np.uint64(0)
    relation_target_subjects = copied("relation_target_subject_ids"); relation_target_subjects[i] = np.uint64(0)
    result = replace(
        normalized,
        present=present,
        feasible=feasible,
        residuals=residuals,
        identity_bound=identity_bound,
        action_ids=action_ids,
        entity_reference_slots=entity_slots,
        cognition_ordinals=ordinals,
        entity_reference_entity_ids=entity_ids,
        argument_coordinates=argument_coordinates,
        argument_values=argument_values,
        objective_item_parent_ids=parents,
        relation_reference_slots=relation_slots,
        relation_reference_event_ids=relation_event_ids,
        relation_source_entity_ids=relation_sources,
        relation_target_entity_ids=relation_targets,
        relation_source_subject_ids=relation_source_subjects,
        relation_target_subject_ids=relation_target_subjects,
    ).normalized()
    if not _candidate_row_is_neutral(result, donor_row):
        raise RuntimeError("candidate residual donor row neutralization failed")
    return result


def reset_donor_episode(
    sim: Any,
    unit: dict[str, Any],
    source: Any,
    *,
    install_source_structure: Callable[..., str],
) -> dict[str, Any]:
    """Start a fresh donor cognition episode while retaining lifetime learned parameters.

    This is study-local assay machinery. It deliberately does not change world/body
    state, shared capacities, production provenance, or other subjects' row-aligned
    candidate residuals.
    """
    vm = sim.subject_vm
    storage = vm.storage
    if storage is None:
        raise RuntimeError("fresh donor episode requires SubjectVM storage")
    if vm.genome_organization is not None:
        raise RuntimeError("fresh donor episode does not admit GenomeOrganization sidecar")
    if vm.interaction_event_reception_owner is not None or vm.prediction_owner is not None:
        raise RuntimeError("fresh donor episode owner map drifted")
    if vm.live_write_ledger is not None or vm.evaluation_ledger is not None:
        raise RuntimeError("fresh donor episode live/evaluation owner map drifted")

    pending_before = _pending_state(vm)
    if (
        pending_before["carried_recall"]
        or pending_before["staged_emission_carriers"]
        or pending_before["staged_emission_carrier_lifecycle"]
    ):
        raise RuntimeError(f"unqualified cross-tick owner is nonempty at H128 boundary: {pending_before}")

    layout = unit["identity_layout"]
    row = int(layout["donor_row"])
    donor_id = int(layout["donor_entity_id"])
    donor_subject = int(layout["donor_subject_id"])
    rows = np.asarray([row], dtype=np.int32)
    entity_ids = np.asarray([donor_id], dtype=np.uint64)
    subject_ids = np.asarray([donor_subject], dtype=np.uint64)

    before_world = _entity_state_hash(sim)
    learned_node = np.asarray(storage.node_learned_bias_delta[row], dtype=np.float32).copy()
    learned_edge = np.asarray(storage.edge_learned_forward_gate_delta[row], dtype=np.float32).copy()
    staged_other_before = _batch_other_rows_sha(vm._staged_candidate_residuals, row)
    last_staged_other_before = _batch_other_rows_sha(vm.last_staged_candidate_residuals, row)
    staged_present_before = vm._staged_candidate_residuals is not None
    last_staged_present_before = vm.last_staged_candidate_residuals is not None
    before = {
        "node_state_nonzero": int(np.count_nonzero(storage.node_state[row])),
        "node_eligibility_nonzero": int(np.count_nonzero(storage.node_eligibility_value[row])),
        "edge_eligibility_nonzero": int(np.count_nonzero(storage.eligibility_value[row])),
        "policy_node_eligibility_nonzero": int(np.count_nonzero(storage.node_policy_eligibility_value[row])),
        "policy_edge_eligibility_nonzero": int(np.count_nonzero(storage.edge_policy_eligibility_value[row])),
        "trace_valid": 0 if vm.trace_storage is None else int(np.count_nonzero(vm.trace_storage.event_valid[row])),
        "thought_event_valid": 0 if vm.thought_event_arena is None else int(np.count_nonzero(vm.thought_event_arena.event_valid[row])),
        "working_set_external": (
            [] if vm.entity_relation_working_set_owner is None
            else [int(x) for x in vm.entity_relation_working_set_owner.entity_id[row, 1:].tolist() if int(x)]
        ),
        "pending": pending_before,
    }

    vm._staged_candidate_residuals = _neutralize_candidate_row(vm._staged_candidate_residuals, row)
    vm.last_staged_candidate_residuals = _neutralize_candidate_row(vm.last_staged_candidate_residuals, row)

    storage.initialize_rows(rows, entity_ids, subject_ids)
    structural_sha = install_source_structure(
        sim,
        donor_row=row,
        task=str(unit["task"]),
        ordinal=int(unit["source_ordinal"]),
        source=source,
    )
    storage.node_learned_bias_delta[row] = learned_node
    storage.edge_learned_forward_gate_delta[row] = learned_edge

    if vm.trace_storage is not None:
        vm.trace_storage.initialize_rows(rows)
    if vm.thought_event_arena is not None:
        vm.thought_event_arena.initialize_rows(rows)
    if vm.entity_relation_working_set_owner is not None:
        vm.entity_relation_working_set_owner.initialize_rows(rows, entity_ids, subject_ids)

    staged_other_after = _batch_other_rows_sha(vm._staged_candidate_residuals, row)
    last_staged_other_after = _batch_other_rows_sha(vm.last_staged_candidate_residuals, row)
    if staged_other_before != staged_other_after or last_staged_other_before != last_staged_other_after:
        raise RuntimeError("fresh donor episode changed foreign candidate residual rows")
    if staged_present_before != (vm._staged_candidate_residuals is not None):
        raise RuntimeError("fresh donor episode changed staged candidate batch presence")
    if last_staged_present_before != (vm.last_staged_candidate_residuals is not None):
        raise RuntimeError("fresh donor episode changed last-staged candidate batch presence")
    if not _candidate_row_is_neutral(vm._staged_candidate_residuals, row):
        raise RuntimeError("fresh donor episode left staged candidate donor row non-neutral")
    if not _candidate_row_is_neutral(vm.last_staged_candidate_residuals, row):
        raise RuntimeError("fresh donor episode left last-staged candidate donor row non-neutral")

    after_world = _entity_state_hash(sim)
    after = {
        "node_state_nonzero": int(np.count_nonzero(storage.node_state[row])),
        "node_eligibility_nonzero": int(np.count_nonzero(storage.node_eligibility_value[row])),
        "edge_eligibility_nonzero": int(np.count_nonzero(storage.eligibility_value[row])),
        "policy_node_eligibility_nonzero": int(np.count_nonzero(storage.node_policy_eligibility_value[row])),
        "policy_edge_eligibility_nonzero": int(np.count_nonzero(storage.edge_policy_eligibility_value[row])),
        "trace_valid": 0 if vm.trace_storage is None else int(np.count_nonzero(vm.trace_storage.event_valid[row])),
        "thought_event_valid": 0 if vm.thought_event_arena is None else int(np.count_nonzero(vm.thought_event_arena.event_valid[row])),
        "working_set_ids": (
            [] if vm.entity_relation_working_set_owner is None
            else [int(x) for x in vm.entity_relation_working_set_owner.entity_id[row].tolist()]
        ),
        "pending": _pending_state(vm),
    }
    if before_world != after_world:
        raise RuntimeError("fresh donor episode changed world/body entity state")
    if not np.array_equal(storage.node_learned_bias_delta[row], learned_node):
        raise RuntimeError("fresh donor episode changed node lifetime learned delta")
    if not np.array_equal(storage.edge_learned_forward_gate_delta[row], learned_edge):
        raise RuntimeError("fresh donor episode changed edge lifetime learned delta")
    if any((
        after["node_state_nonzero"], after["node_eligibility_nonzero"], after["edge_eligibility_nonzero"],
        after["policy_node_eligibility_nonzero"], after["policy_edge_eligibility_nonzero"],
        after["trace_valid"], after["thought_event_valid"],
    )):
        raise RuntimeError(f"fresh donor episode retained episodic neural state: {after}")
    if after["working_set_ids"] != [donor_id, 0, 0, 0, 0]:
        raise RuntimeError(f"fresh donor working set is not owner-only: {after['working_set_ids']}")

    return {
        "world_body_hash_unchanged": True,
        "structural_sha256": structural_sha,
        "learned_node_sha256": hashlib.sha256(learned_node.tobytes()).hexdigest(),
        "learned_edge_sha256": hashlib.sha256(learned_edge.tobytes()).hexdigest(),
        "learned_l1": float(
            np.sum(np.abs(learned_node), dtype=np.float64)
            + np.sum(np.abs(learned_edge), dtype=np.float64)
        ),
        "candidate_residual": {
            "staged_present_before": staged_present_before,
            "last_staged_present_before": last_staged_present_before,
            "staged_other_rows_unchanged": staged_other_before == staged_other_after,
            "last_staged_other_rows_unchanged": last_staged_other_before == last_staged_other_after,
            "staged_donor_neutral_after": _candidate_row_is_neutral(vm._staged_candidate_residuals, row),
            "last_staged_donor_neutral_after": _candidate_row_is_neutral(vm.last_staged_candidate_residuals, row),
        },
        "before": before,
        "after": after,
    }
