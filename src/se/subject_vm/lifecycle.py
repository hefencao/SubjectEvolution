"""Lifecycle hooks for inherited and bounded-mutated Subject Graph structure."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import SUBJECT_VM_FEEDBACK_EVENT_WIDTH, SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA
from .storage import SubjectVMStorage
from .feedback_ingress import SubjectVMFeedbackIngressAccounting
from .signal_projection import SubjectVMSignalProjectionAccounting
from .target_projection import SubjectVMSignalTargetProjectionAccounting
from .thought_event import SubjectVMThoughtEventRecallAccounting

SUBJECT_VM_NO_MUTATION_SCHEMA = "none-v1"
SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA = "bounded-recall-structure-birth-mutation-v1"
_MASK64 = (1 << 64) - 1


@dataclass(frozen=True)
class SubjectVMMutationPlan:
    """Explicit mutation selection for one Subject VM birth batch."""

    schema: str = SUBJECT_VM_NO_MUTATION_SCHEMA


def _mix64(value: int) -> int:
    value = (int(value) + 0x9E3779B97F4A7C15) & _MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (value ^ (value >> 31)) & _MASK64


def _draw(seed: int, stream: int) -> float:
    mixed = _mix64(int(seed) ^ _mix64(int(stream) + 1))
    return float((mixed >> 11) * (1.0 / (1 << 53)))


def _signed_unit(seed: int, stream: int) -> float:
    # Deterministic, bounded approximately-normal perturbation without consuming
    # the simulation random stream.  The 12-uniform sum is centered at zero.
    return sum(_draw(seed, stream * 16 + offset) for offset in range(12)) - 6.0


def _identity_seed(
    *,
    parent_entity_id: int,
    child_entity_id: int,
    child_subject_id: int,
) -> int:
    return _mix64(
        int(parent_entity_id)
        ^ _mix64(int(child_entity_id))
        ^ _mix64(int(child_subject_id) << 1)
    )




def _account_neutralization_cost(
    storage: SubjectVMStorage,
    report: dict[str, int],
    accounting: SubjectVMThoughtEventRecallAccounting,
) -> None:
    cfg = storage.cfg.thought_event.recall.structure_evolution.phenotype_cost
    if not cfg.enabled:
        return
    accounting.counted_structure_neutralization_cost_units += (
        int(report["neutralized_recall_paths"]) * int(cfg.neutralized_path_cost_units)
        + int(report["neutralized_edges"]) * int(cfg.neutralized_edge_cost_units)
    )


def _mutate_recall_structure_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMThoughtEventRecallAccounting,
) -> None:
    cfg = storage.cfg.thought_event.recall.structure_evolution
    accounting.inherited_births += 1
    report = storage.neutralize_invalid_recall_structure(
        np.asarray([child_row], dtype=np.int32)
    )
    accounting.neutralized_recall_paths += int(report["neutralized_recall_paths"])
    accounting.neutralized_edges += int(report["neutralized_edges"])
    _account_neutralization_cost(storage, report, accounting)

    seed = _identity_seed(
        parent_entity_id=int(storage.owner_entity_id[parent_row]),
        child_entity_id=int(child_entity_id),
        child_subject_id=int(child_subject_id),
    )
    if _draw(seed, 0) >= float(cfg.mutation_probability):
        return

    changed_fields = 0
    active = np.flatnonzero(
        storage.node_expressed[child_row]
        & (storage.node_recall_port[child_row] >= 0)
    )
    expressed_nodes = np.flatnonzero(storage.node_expressed[child_row])
    host: int | None = int(active[0]) if active.size else None

    if _draw(seed, 1) < float(cfg.port_mutation_probability) and expressed_nodes.size:
        if host is None:
            host = int(expressed_nodes[int(_draw(seed, 2) * expressed_nodes.size) % expressed_nodes.size])
        choice_count = int(storage.cfg.trace.token_width) + 1
        choice = int(_draw(seed, 3) * choice_count) % choice_count
        new_port = -1 if choice == int(storage.cfg.trace.token_width) else choice
        storage.node_recall_port[child_row, host] = np.int16(new_port)
        if new_port < 0:
            storage.node_recall_gate[child_row, host] = np.float32(0.0)
        accounting.port_mutations += 1
        changed_fields += 1

    active = np.flatnonzero(
        storage.node_expressed[child_row]
        & (storage.node_recall_port[child_row] >= 0)
    )
    host = int(active[0]) if active.size else host
    if (
        host is not None
        and int(storage.node_recall_port[child_row, host]) >= 0
        and _draw(seed, 4) < float(cfg.gate_mutation_probability)
    ):
        current = float(storage.node_recall_gate[child_row, host])
        proposal = current + float(cfg.gate_mutation_std) * _signed_unit(seed, 5)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1e-7:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1e-4)
            proposal = float(np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max)))
        storage.node_recall_gate[child_row, host] = np.float32(proposal)
        accounting.gate_mutations += 1
        changed_fields += 1

    if (
        host is not None
        and int(storage.node_recall_port[child_row, host]) >= 0
        and _draw(seed, 6) < float(cfg.routing_mutation_probability)
    ):
        expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
        if expressed_edges.size:
            outgoing = expressed_edges[
                storage.edge_source[child_row, expressed_edges] == host
            ]
            candidates = outgoing if outgoing.size else expressed_edges
            edge = int(candidates[int(_draw(seed, 7) * candidates.size) % candidates.size])
            later = expressed_nodes[
                storage.node_activation_phase[child_row, expressed_nodes]
                > storage.node_activation_phase[child_row, host]
            ]
            if later.size:
                target = int(later[int(_draw(seed, 8) * later.size) % later.size])
                storage.edge_delay[child_row, edge] = np.uint16(0)
            else:
                alternatives = expressed_nodes[expressed_nodes != host]
                if alternatives.size:
                    target = int(
                        alternatives[
                            int(_draw(seed, 8) * alternatives.size) % alternatives.size
                        ]
                    )
                    storage.edge_delay[child_row, edge] = np.uint16(1)
                else:
                    target = -1
            if target >= 0:
                storage.edge_source[child_row, edge] = np.int32(host)
                storage.edge_target[child_row, edge] = np.int32(target)
                accounting.routing_mutations += 1
                changed_fields += 1

    report = storage.neutralize_invalid_recall_structure(
        np.asarray([child_row], dtype=np.int32)
    )
    accounting.neutralized_recall_paths += int(report["neutralized_recall_paths"])
    accounting.neutralized_edges += int(report["neutralized_edges"])
    _account_neutralization_cost(storage, report, accounting)
    if changed_fields:
        accounting.mutated_births += 1
        accounting.counted_birth_mutation_cost_units += int(
            cfg.birth_mutation_base_cost_units
        ) + changed_fields * int(cfg.birth_mutation_per_field_cost_units)



def _mutate_feedback_ingress_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMFeedbackIngressAccounting,
) -> None:
    """Apply FB-I2 bounded identity-derived birth mutation to feedback paths."""
    cfg = storage.cfg.feedback_ingress.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _identity_seed(
        parent_entity_id=int(storage.owner_entity_id[parent_row]),
        child_entity_id=int(child_entity_id),
        child_subject_id=int(child_subject_id),
    )
    if _draw(seed, 60) >= float(cfg.mutation_probability):
        return
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size == 0:
        return
    host = int(expressed[int(_draw(seed, 61) * expressed.size) % expressed.size])
    changed = False
    if _draw(seed, 62) < float(cfg.port_mutation_probability):
        choices = int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH) + 1
        choice = int(_draw(seed, 63) * choices) % choices
        new_port = -1 if choice == int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH) else choice
        storage.node_feedback_port[child_row, host] = np.int16(new_port)
        if new_port < 0:
            storage.node_feedback_gate[child_row, host] = np.float32(0.0)
        elif float(storage.node_feedback_gate[child_row, host]) == 0.0:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            storage.node_feedback_gate[child_row, host] = np.float32(
                np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max))
            )
        accounting.port_mutations += 1
        changed = True
    if (
        int(storage.node_feedback_port[child_row, host]) >= 0
        and _draw(seed, 64) < float(cfg.gate_mutation_probability)
    ):
        proposal = float(storage.node_feedback_gate[child_row, host]) + float(
            cfg.gate_mutation_std
        ) * _signed_unit(seed, 65)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1.0e-7:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            proposal = float(
                np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max))
            )
        storage.node_feedback_gate[child_row, host] = np.float32(proposal)
        accounting.gate_mutations += 1
        changed = True
    active = np.flatnonzero(
        storage.node_expressed[child_row] & (storage.node_feedback_port[child_row] >= 0)
    )
    max_paths = int(storage.cfg.feedback_ingress.max_ingress_paths)
    while active.size > max_paths:
        victim_index = int(_draw(seed, 66 + int(active.size)) * active.size) % active.size
        victim = int(active[victim_index])
        storage.node_feedback_port[child_row, victim] = np.int16(-1)
        storage.node_feedback_gate[child_row, victim] = np.float32(0.0)
        accounting.neutralized_excess_paths += 1
        changed = True
        active = np.flatnonzero(
            storage.node_expressed[child_row] & (storage.node_feedback_port[child_row] >= 0)
        )
    if changed:
        accounting.mutated_births += 1

def _mutate_signal_projection_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMSignalProjectionAccounting,
) -> None:
    cfg = storage.cfg.signal_projection.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _identity_seed(
        parent_entity_id=int(storage.owner_entity_id[parent_row]),
        child_entity_id=int(child_entity_id),
        child_subject_id=int(child_subject_id),
    )
    if _draw(seed, 40) >= float(cfg.mutation_probability):
        return
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size == 0:
        return
    active = np.flatnonzero(
        storage.node_expressed[child_row] & (storage.node_signal_port[child_row] >= 0)
    )
    host = int(active[0]) if active.size else int(
        expressed[int(_draw(seed, 41) * expressed.size) % expressed.size]
    )
    changed = False
    if _draw(seed, 42) < float(cfg.port_mutation_probability):
        choices = int(storage.cfg.signal_projection.carrier_width) + 1
        choice = int(_draw(seed, 43) * choices) % choices
        new_port = -1 if choice == int(storage.cfg.signal_projection.carrier_width) else choice
        storage.node_signal_port[child_row, host] = np.int16(new_port)
        if new_port < 0:
            storage.node_signal_gate[child_row, host] = np.float32(0.0)
        elif float(storage.node_signal_gate[child_row, host]) == 0.0:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            storage.node_signal_gate[child_row, host] = np.float32(
                np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max))
            )
        accounting.port_mutations += 1
        changed = True
    if (
        int(storage.node_signal_port[child_row, host]) >= 0
        and _draw(seed, 44) < float(cfg.gate_mutation_probability)
    ):
        proposal = float(storage.node_signal_gate[child_row, host]) + float(
            cfg.gate_mutation_std
        ) * _signed_unit(seed, 45)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1.0e-7:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            proposal = float(np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max)))
        storage.node_signal_gate[child_row, host] = np.float32(proposal)
        accounting.gate_mutations += 1
        changed = True
    # Deterministically keep only the lowest-index paths if mutation would exceed
    # the configured bounded phenotype.  This is structural neutralization, not
    # semantic selection.
    active = np.flatnonzero(
        storage.node_expressed[child_row] & (storage.node_signal_port[child_row] >= 0)
    )
    excess = active[int(storage.cfg.signal_projection.max_active_paths):]
    if excess.size:
        storage.node_signal_port[child_row, excess] = np.int16(-1)
        storage.node_signal_gate[child_row, excess] = np.float32(0.0)
        changed = True
    if changed:
        accounting.mutated_births += 1


def _mutate_signal_target_projection_row(
    storage: SubjectVMStorage, *, parent_row: int, child_row: int, child_entity_id: int, child_subject_id: int, accounting: SubjectVMSignalTargetProjectionAccounting,
) -> None:
    cfg = storage.cfg.signal_target_projection.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _identity_seed(parent_entity_id=int(storage.owner_entity_id[parent_row]), child_entity_id=int(child_entity_id), child_subject_id=int(child_subject_id))
    if _draw(seed, 50) >= float(cfg.mutation_probability):
        return
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size == 0:
        return
    active = np.flatnonzero(storage.node_expressed[child_row] & (storage.node_target_port[child_row] >= 0))
    host = int(active[0]) if active.size else int(expressed[int(_draw(seed, 51) * expressed.size) % expressed.size])
    changed = False
    if _draw(seed, 52) < float(cfg.port_mutation_probability):
        choices = int(storage.cfg.signal_target_projection.target_width) + 1
        choice = int(_draw(seed, 53) * choices) % choices
        new_port = -1 if choice == int(storage.cfg.signal_target_projection.target_width) else choice
        storage.node_target_port[child_row, host] = np.int16(new_port)
        if new_port < 0:
            storage.node_target_gate[child_row, host] = np.float32(0.0)
        elif float(storage.node_target_gate[child_row, host]) == 0.0:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            storage.node_target_gate[child_row, host] = np.float32(np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max)))
        accounting.port_mutations += 1; changed = True
    if int(storage.node_target_port[child_row, host]) >= 0 and _draw(seed, 54) < float(cfg.gate_mutation_probability):
        proposal = float(storage.node_target_gate[child_row, host]) + float(cfg.gate_mutation_std) * _signed_unit(seed, 55)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1.0e-7:
            proposal = float(np.clip(max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4), float(cfg.gate_min), float(cfg.gate_max)))
        storage.node_target_gate[child_row, host] = np.float32(proposal)
        accounting.gate_mutations += 1; changed = True
    active = np.flatnonzero(storage.node_expressed[child_row] & (storage.node_target_port[child_row] >= 0))
    excess = active[int(storage.cfg.signal_target_projection.max_active_paths):]
    if excess.size:
        storage.node_target_port[child_row, excess] = np.int16(-1); storage.node_target_gate[child_row, excess] = np.float32(0.0); changed = True
    if changed:
        accounting.mutated_births += 1


def inherit_birth_rows(
    storage: SubjectVMStorage,
    *,
    parent_rows: np.ndarray,
    child_rows: np.ndarray,
    child_entity_ids: np.ndarray,
    child_subject_ids: np.ndarray,
    mutation: SubjectVMMutationPlan | None = None,
    accounting: SubjectVMThoughtEventRecallAccounting | None = None,
    feedback_ingress_accounting: SubjectVMFeedbackIngressAccounting | None = None,
    signal_projection_accounting: SubjectVMSignalProjectionAccounting | None = None,
    signal_target_projection_accounting: SubjectVMSignalTargetProjectionAccounting | None = None,
) -> None:
    evolution_cfg = storage.cfg.thought_event.recall.structure_evolution
    plan = mutation or SubjectVMMutationPlan(
        schema=(
            SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA
            if evolution_cfg.enabled
            else SUBJECT_VM_NO_MUTATION_SCHEMA
        )
    )
    if plan.schema not in {
        SUBJECT_VM_NO_MUTATION_SCHEMA,
        SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA,
    }:
        raise ValueError("unsupported Subject VM mutation plan")
    if plan.schema == SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA:
        if not evolution_cfg.enabled or evolution_cfg.schema != SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA:
            raise ValueError("Subject VM recall mutation requires enabled T9 config")
        if accounting is None:
            raise ValueError("Subject VM recall mutation requires accounting")

    parents = np.asarray(parent_rows, dtype=np.int32)
    children = np.asarray(child_rows, dtype=np.int32)
    child_entities = np.asarray(child_entity_ids, dtype=np.uint64)
    child_subjects = np.asarray(child_subject_ids, dtype=np.uint64)
    storage.inherit_structure(parents, children, child_entities, child_subjects)
    if storage.cfg.feedback_ingress.enabled:
        if feedback_ingress_accounting is None:
            raise ValueError("Subject VM feedback ingress inheritance requires accounting")
        for parent, child, entity_id, subject_id in zip(
            parents.tolist(),
            children.tolist(),
            child_entities.tolist(),
            child_subjects.tolist(),
            strict=True,
        ):
            _mutate_feedback_ingress_row(
                storage,
                parent_row=int(parent),
                child_row=int(child),
                child_entity_id=int(entity_id),
                child_subject_id=int(subject_id),
                accounting=feedback_ingress_accounting,
            )
    if storage.cfg.signal_projection.enabled:
        if signal_projection_accounting is None:
            raise ValueError("Subject VM signal projection inheritance requires accounting")
        for parent, child, entity_id, subject_id in zip(
            parents.tolist(),
            children.tolist(),
            child_entities.tolist(),
            child_subjects.tolist(),
            strict=True,
        ):
            _mutate_signal_projection_row(
                storage,
                parent_row=int(parent),
                child_row=int(child),
                child_entity_id=int(entity_id),
                child_subject_id=int(subject_id),
                accounting=signal_projection_accounting,
            )
    if storage.cfg.signal_target_projection.enabled:
        if signal_target_projection_accounting is None:
            raise ValueError("Subject VM signal target projection inheritance requires accounting")
        for parent, child, entity_id, subject_id in zip(
            parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), strict=True,
        ):
            _mutate_signal_target_projection_row(
                storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=signal_target_projection_accounting,
            )
    if plan.schema == SUBJECT_VM_NO_MUTATION_SCHEMA:
        storage.validate_internal()
        return
    assert accounting is not None
    for parent, child, entity_id, subject_id in zip(
        parents.tolist(),
        children.tolist(),
        child_entities.tolist(),
        child_subjects.tolist(),
        strict=True,
    ):
        _mutate_recall_structure_row(
            storage,
            parent_row=int(parent),
            child_row=int(child),
            child_entity_id=int(entity_id),
            child_subject_id=int(subject_id),
            accounting=accounting,
        )
    storage.validate_internal()


def release_dead_rows(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    expected_entity_ids: np.ndarray,
    expected_subject_ids: np.ndarray,
) -> None:
    normalized = np.asarray(rows, dtype=np.int32)
    if normalized.size == 0:
        return
    if not np.array_equal(
        storage.owner_entity_id[normalized],
        np.asarray(expected_entity_ids, dtype=np.uint64),
    ):
        raise ValueError("Subject VM death hook received stale entity IDs")
    if not np.array_equal(
        storage.owner_subject_id[normalized],
        np.asarray(expected_subject_ids, dtype=np.uint64),
    ):
        raise ValueError("Subject VM death hook received stale subject IDs")
    storage.clear_rows(normalized)


def compact_rows(
    storage: SubjectVMStorage,
    *,
    source_rows: np.ndarray,
    destination_rows: np.ndarray,
) -> None:
    storage.move_rows(source_rows, destination_rows)


__all__ = [
    "SUBJECT_VM_NO_MUTATION_SCHEMA",
    "SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA",
    "SubjectVMMutationPlan",
    "compact_rows",
    "inherit_birth_rows",
    "release_dead_rows",
]
