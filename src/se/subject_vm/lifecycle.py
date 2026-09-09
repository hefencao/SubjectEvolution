"""Lifecycle hooks for inherited and bounded-mutated Subject Graph structure."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import (
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    subject_vm_feedback_event_width,
    subject_vm_input_port_width,
    subject_vm_recall_input_width,
)
from .input_address_mutation import sample_schema_factorized_input_port
from .storage import ACTIVATION_PHASE_MASK, SUPPORTED_OPERATOR_IDS, SubjectVMStorage
from .feedback_ingress import SubjectVMFeedbackIngressAccounting
from .feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from .topology_evolution import SubjectVMTopologyEvolutionAccounting
from .signal_projection import SubjectVMSignalProjectionAccounting
from .epistemic_readback import SubjectVMEpistemicReadbackAccounting
from .target_projection import SubjectVMSignalTargetProjectionAccounting
from .thought_event import SubjectVMThoughtEventRecallAccounting

SUBJECT_VM_NO_MUTATION_SCHEMA = "none-v1"
SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA = "bounded-recall-structure-birth-mutation-v1"
_MASK64 = (1 << 64) - 1
# Namespace 0 preserves the historical identity-derived mutation stream exactly.
# Only owners with an actual cross-owner stream collision receive a non-zero
# namespace so unrelated deterministic birth mutation remains byte-for-byte stable.
_MUTATION_NAMESPACE_FEEDBACK_PLASTICITY = 0x46504C41  # "FPLA"
_MUTATION_NAMESPACE_NODE_GENE_LINKAGE = 0x4E474C4B  # "NGLK"
_MUTATION_NAMESPACE_EPISTEMIC_READBACK = 0x45505242  # "EPRB"


@dataclass
class SubjectVMNodeLocalMutationLinkageAccounting:
    enabled_births: int = 0
    linked_host_births: int = 0
    empty_expressed_births: int = 0


@dataclass(frozen=True)
class SubjectVMMutationPlan:
    """Explicit mutation selection for one Subject VM birth batch."""

    schema: str = SUBJECT_VM_NO_MUTATION_SCHEMA


def _mix64(value: int) -> int:
    value = (int(value) + 0x9E3779B97F4A7C15) & _MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (value ^ (value >> 31)) & _MASK64


def _mutation_namespace_seed(seed: int, namespace: int) -> int:
    """Return a stable owner-local mutation seed while preserving namespace 0 exactly."""
    ns = int(namespace)
    if ns == 0:
        return int(seed)
    return _mix64(int(seed) ^ _mix64(ns))


def _draw(seed: int, stream: int, *, namespace: int = 0) -> float:
    namespaced_seed = _mutation_namespace_seed(seed, namespace)
    mixed = _mix64(int(namespaced_seed) ^ _mix64(int(stream) + 1))
    return float((mixed >> 11) * (1.0 / (1 << 53)))


def _signed_unit(seed: int, stream: int, *, namespace: int = 0) -> float:
    # Deterministic, bounded approximately-normal perturbation without consuming
    # the simulation random stream.  The 12-uniform sum is centered at zero.
    return sum(
        _draw(seed, stream * 16 + offset, namespace=namespace)
        for offset in range(12)
    ) - 6.0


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


def _resolved_birth_identity_seed(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_entity_id: int,
    child_subject_id: int,
    identity_seed_override: int | None = None,
) -> int:
    if identity_seed_override is not None:
        return int(identity_seed_override) & _MASK64
    return _identity_seed(
        parent_entity_id=int(storage.owner_entity_id[int(parent_row)]),
        child_entity_id=int(child_entity_id),
        child_subject_id=int(child_subject_id),
    )



def _linked_node_local_mutation_host(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMNodeLocalMutationLinkageAccounting,
    identity_seed_override: int | None = None,
) -> int | None:
    """Select one role-neutral expressed-node host for this child birth.

    Disabled linkage performs no draw.  Enabled linkage uses an isolated NGLK
    namespace and therefore cannot collide with any existing mutation owner.
    """
    cfg = storage.cfg.node_local_mutation_linkage
    if not cfg.enabled:
        return None
    accounting.enabled_births += 1
    expressed = np.flatnonzero(storage.node_expressed[int(child_row)])
    if expressed.size == 0:
        accounting.empty_expressed_births += 1
        return None
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
    )
    host = int(
        expressed[
            int(
                _draw(
                    seed,
                    0,
                    namespace=_MUTATION_NAMESPACE_NODE_GENE_LINKAGE,
                )
                * expressed.size
            )
            % expressed.size
        ]
    )
    accounting.linked_host_births += 1
    return host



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

    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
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
        recall_width = subject_vm_recall_input_width(
            token_width=storage.cfg.trace.token_width,
            recall=storage.cfg.thought_event.recall,
        )
        choice_count = int(recall_width) + 1
        choice = int(_draw(seed, 3) * choice_count) % choice_count
        new_port = -1 if choice == int(recall_width) else choice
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



def _disable_edge(storage: SubjectVMStorage, *, row: int, edge: int) -> None:
    storage.edge_expressed[row, edge] = False
    storage.edge_source[row, edge] = np.int32(-1)
    storage.edge_target[row, edge] = np.int32(-1)
    storage.edge_forward_gate[row, edge] = np.float32(0.0)
    storage.edge_learned_forward_gate_delta[row, edge] = np.float32(0.0)
    storage.edge_delay[row, edge] = np.uint16(0)
    storage.edge_bandwidth[row, edge] = np.float32(0.0)
    storage.edge_phase_mask[row, edge] = np.uint8(0)
    storage.edge_eligibility_gate[row, edge] = np.float32(0.0)
    storage.eligibility_value[row, edge] = np.float32(0.0)
    storage.eligibility_age[row, edge] = np.uint16(0)
    storage.plasticity_flags[row, edge] = np.uint8(0)


def _disable_node(storage: SubjectVMStorage, *, row: int, node: int) -> int:
    incident = np.flatnonzero(
        storage.edge_expressed[row]
        & ((storage.edge_source[row] == node) | (storage.edge_target[row] == node))
    )
    for edge in incident.tolist():
        _disable_edge(storage, row=row, edge=int(edge))
    storage.node_expressed[row, node] = False
    storage.node_operator_id[row, node] = np.uint16(0)
    storage.node_state[row, node] = np.float32(0.0)
    storage.node_activation_phase[row, node] = np.uint16(0)
    storage.node_bias[row, node] = np.float32(0.0)
    storage.node_learned_bias_delta[row, node] = np.float32(0.0)
    storage.node_retention[row, node] = np.float32(0.0)
    storage.node_modulation_gate[row, node] = np.float32(0.0)
    storage.node_structured_operation_field_readout_coeff[row, node] = np.float32(0.0)
    for port_name, gate_name in (
        ("node_input_port", "node_input_gate"),
        ("node_output_port", "node_output_gate"),
        ("node_trace_port", "node_trace_gate"),
        ("node_signal_port", "node_signal_gate"),
        ("node_epistemic_query_port", "node_epistemic_query_gate"),
        ("node_target_port", "node_target_gate"),
        ("node_recall_port", "node_recall_gate"),
        ("node_feedback_port", "node_feedback_gate"),
    ):
        getattr(storage, port_name)[row, node] = np.int16(-1)
        getattr(storage, gate_name)[row, node] = np.float32(0.0)
    storage.node_epistemic_request_gate[row, node] = np.float32(0.0)
    storage.node_eligibility_gate[row, node] = np.float32(0.0)
    storage.node_eligibility_value[row, node] = np.float32(0.0)
    storage.node_eligibility_age[row, node] = np.uint16(0)
    storage.node_plasticity_flags[row, node] = np.uint8(0)
    return int(incident.size)


def _mutated_period(cfg: object, seed: int, stream: int, current: int) -> int:
    """Role-neutral bounded mutation for the existing activation-period field."""
    maximum = int(cfg.max_activation_period)
    current_value = int(current)
    if 1 <= current_value <= maximum:
        offset = 1 + int(_draw(seed, stream) * (maximum - 1)) % (maximum - 1)
        return 1 + ((current_value - 1 + offset) % maximum)
    return 1 + int(_draw(seed, stream) * maximum) % maximum


def _mutated_bias(cfg: object, seed: int, stream: int, current: float) -> float:
    """Role-neutral bounded additive mutation for the existing base node bias."""
    low = float(cfg.bias_min)
    high = float(cfg.bias_max)
    std = float(cfg.bias_mutation_std)
    proposal = float(np.clip(float(current) + std * _signed_unit(seed, stream), low, high))
    if np.isclose(proposal, float(current), rtol=0.0, atol=1.0e-8):
        step = max(std * 0.5, 1.0e-4)
        if float(current) <= low + 1.0e-8:
            proposal = min(high, low + step)
        elif float(current) >= high - 1.0e-8:
            proposal = max(low, high - step)
        elif _draw(seed, stream + 1) < 0.5:
            proposal = max(low, float(current) - step)
        else:
            proposal = min(high, float(current) + step)
    return float(proposal)


def _mutated_retention(cfg: object, seed: int, stream: int, current: float) -> float:
    """Role-neutral bounded mutation for the existing retained-state coefficient."""
    low = float(cfg.retention_min)
    high = float(cfg.retention_max)
    std = float(cfg.retention_mutation_std)
    proposal = float(np.clip(float(current) + std * _signed_unit(seed, stream), low, high))
    if np.isclose(proposal, float(current), rtol=0.0, atol=1.0e-8):
        step = max(std * 0.5, 1.0e-4)
        if float(current) <= low + 1.0e-8:
            proposal = min(high, low + step)
        elif float(current) >= high - 1.0e-8:
            proposal = max(low, high - step)
        else:
            proposal = min(high, float(current) + step)
    return float(proposal)


def _nonzero_gate(
    cfg: object,
    seed: int,
    stream: int,
    current: float = 0.0,
    *,
    namespace: int = 0,
) -> float:
    proposal = float(current) + float(cfg.gate_mutation_std) * _signed_unit(
        seed, stream, namespace=namespace
    )
    proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
    if abs(proposal) < 1.0e-7:
        fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
        sign = -1.0 if _draw(seed, stream + 1, namespace=namespace) < 0.5 else 1.0
        proposal = float(np.clip(sign * fallback, float(cfg.gate_min), float(cfg.gate_max)))
    return proposal


def _mutate_topology_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMTopologyEvolutionAccounting,
    linked_node_host: int | None = None,
    identity_seed_override: int | None = None,
    force_outer_hit: bool = False,
) -> None:
    """Apply SG-06A role-neutral bounded birth mutation to generic graph structure."""
    cfg = storage.cfg.topology_evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
    )
    if not force_outer_hit and _draw(seed, 80) >= float(cfg.mutation_probability):
        return

    changed_fields = 0

    if storage.node_capacity and _draw(seed, 81) < float(cfg.node_expression_probability):
        node = int(_draw(seed, 82) * storage.node_capacity) % storage.node_capacity
        if bool(storage.node_expressed[child_row, node]):
            removed = _disable_node(storage, row=child_row, node=node)
            accounting.neutralized_nodes += 1
            accounting.neutralized_edges += removed
        else:
            storage.node_expressed[child_row, node] = True
            storage.node_operator_id[child_row, node] = np.uint16(0)
            storage.node_activation_phase[child_row, node] = np.uint16(
                int(_draw(seed, 83) * (int(cfg.max_activation_phase) + 1))
            )
            storage.node_state[child_row, node] = np.float32(0.0)
        accounting.node_expression_mutations += 1
        changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 84) < float(cfg.node_operator_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 85) * expressed.size) % expressed.size])
        operators = tuple(sorted(int(value) for value in SUPPORTED_OPERATOR_IDS))
        current = int(storage.node_operator_id[child_row, node])
        alternatives = [value for value in operators if value != current]
        if alternatives:
            choice = alternatives[int(_draw(seed, 86) * len(alternatives)) % len(alternatives)]
            storage.node_operator_id[child_row, node] = np.uint16(choice)
            accounting.node_operator_mutations += 1
            changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 87) < float(cfg.node_phase_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 88) * expressed.size) % expressed.size])
        phase_count = int(cfg.max_activation_phase) + 1
        current = int(storage.node_activation_phase[child_row, node])
        if phase_count > 1:
            offset = 1 + int(_draw(seed, 89) * (phase_count - 1)) % (phase_count - 1)
            storage.node_activation_phase[child_row, node] = np.uint16((current + offset) % phase_count)
            accounting.node_phase_mutations += 1
            changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and cfg.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA:
        address_hit = _draw(seed, 90) < float(cfg.node_input_probability)
        presence_hit = _draw(seed, 800) < float(cfg.node_input_presence_probability)
        if address_hit or presence_hit:
            node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 91) * expressed.size) % expressed.size])
            current_port = int(storage.node_input_port[child_row, node])
            current_gate = float(storage.node_input_gate[child_row, node])
            valid_prestate = current_port >= 0 or current_gate == 0.0
            if valid_prestate and presence_hit:
                if current_port >= 0:
                    storage.node_input_port[child_row, node] = np.int16(-1)
                    storage.node_input_gate[child_row, node] = np.float32(0.0)
                else:
                    port = sample_schema_factorized_input_port(
                        storage.cfg.activation, disable_probability=0.0,
                        draw=lambda stream: _draw(seed, stream), stream_base=700,
                    )
                    storage.node_input_port[child_row, node] = np.int16(port)
                    storage.node_input_gate[child_row, node] = np.float32(
                        _nonzero_gate(cfg, seed, 93, current_gate)
                    )
                accounting.node_input_presence_mutations += 1
                accounting.node_input_mutations += 1
                changed_fields += 1
                if address_hit:
                    accounting.node_input_address_suppressed_by_presence += 1
            elif valid_prestate and address_hit:
                if current_port < 0:
                    accounting.node_input_address_unbound_noops += 1
                else:
                    port = sample_schema_factorized_input_port(
                        storage.cfg.activation, disable_probability=0.0,
                        draw=lambda stream: _draw(seed, stream), stream_base=700,
                    )
                    if port == current_port:
                        accounting.node_input_address_same_noops += 1
                    else:
                        storage.node_input_port[child_row, node] = np.int16(port)
                        accounting.node_input_address_mutations += 1
                        accounting.node_input_mutations += 1
                        changed_fields += 1
    elif expressed.size and _draw(seed, 90) < float(cfg.node_input_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 91) * expressed.size) % expressed.size])
        if cfg.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA:
            input_width = subject_vm_input_port_width(storage.cfg.activation)
            choice = int(_draw(seed, 92) * (input_width + 1)) % (input_width + 1)
            port = -1 if choice == input_width else choice
        elif cfg.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA:
            port = sample_schema_factorized_input_port(
                storage.cfg.activation,
                disable_probability=float(cfg.node_input_disable_probability),
                draw=lambda stream: _draw(seed, stream),
                stream_base=700,
            )
        else:  # Config validation should make this unreachable.
            raise RuntimeError("unsupported SubjectVM input address mutation schema")
        storage.node_input_port[child_row, node] = np.int16(port)
        storage.node_input_gate[child_row, node] = np.float32(
            0.0 if port < 0 else _nonzero_gate(cfg, seed, 93, float(storage.node_input_gate[child_row, node]))
        )
        accounting.node_input_mutations += 1
        changed_fields += 1

    # Generic cognition-token output projection.  The topology owner sees only
    # the trace coordinate width; it does not inspect consumer/query semantics.
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 600) < float(cfg.node_trace_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 601) * expressed.size) % expressed.size])
        trace_width = int(storage.cfg.trace.token_width)
        choice = int(_draw(seed, 602) * (trace_width + 1)) % (trace_width + 1)
        port = -1 if choice == trace_width else choice
        storage.node_trace_port[child_row, node] = np.int16(port)
        storage.node_trace_gate[child_row, node] = np.float32(
            0.0 if port < 0 else _nonzero_gate(cfg, seed, 603, float(storage.node_trace_gate[child_row, node]))
        )
        accounting.node_trace_mutations += 1
        changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 95) < float(cfg.node_output_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 96) * expressed.size) % expressed.size])
        choice = int(_draw(seed, 97) * 9) % 9
        port = -1 if choice == 8 else choice
        storage.node_output_port[child_row, node] = np.int16(port)
        storage.node_output_gate[child_row, node] = np.float32(
            0.0 if port < 0 else _nonzero_gate(cfg, seed, 98, float(storage.node_output_gate[child_row, node]))
        )
        accounting.node_output_mutations += 1
        changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if storage.edge_capacity and _draw(seed, 100) < float(cfg.edge_expression_probability):
        edge = int(_draw(seed, 101) * storage.edge_capacity) % storage.edge_capacity
        if bool(storage.edge_expressed[child_row, edge]):
            _disable_edge(storage, row=child_row, edge=edge)
        elif expressed.size:
            source = int(expressed[int(_draw(seed, 102) * expressed.size) % expressed.size])
            target = int(expressed[int(_draw(seed, 103) * expressed.size) % expressed.size])
            storage.edge_expressed[child_row, edge] = True
            storage.edge_source[child_row, edge] = np.int32(source)
            storage.edge_target[child_row, edge] = np.int32(target)
            storage.edge_delay[child_row, edge] = np.uint16(1)
            storage.edge_forward_gate[child_row, edge] = np.float32(_nonzero_gate(cfg, seed, 104))
            storage.edge_bandwidth[child_row, edge] = np.float32(
                max(float(cfg.bandwidth_min), min(float(cfg.bandwidth_max), 1.0))
            )
            storage.edge_phase_mask[child_row, edge] = ACTIVATION_PHASE_MASK
        accounting.edge_expression_mutations += 1
        changed_fields += 1

    expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed_edges.size and expressed.size and _draw(seed, 106) < float(cfg.edge_routing_probability):
        edge = int(expressed_edges[int(_draw(seed, 107) * expressed_edges.size) % expressed_edges.size])
        source = int(expressed[int(_draw(seed, 108) * expressed.size) % expressed.size])
        target = int(expressed[int(_draw(seed, 109) * expressed.size) % expressed.size])
        storage.edge_source[child_row, edge] = np.int32(source)
        storage.edge_target[child_row, edge] = np.int32(target)
        zero_delay_valid = int(storage.node_activation_phase[child_row, source]) < int(storage.node_activation_phase[child_row, target])
        storage.edge_delay[child_row, edge] = np.uint16(0 if zero_delay_valid and _draw(seed, 110) < 0.5 else 1)
        storage.edge_phase_mask[child_row, edge] = ACTIVATION_PHASE_MASK
        accounting.edge_routing_mutations += 1
        changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 510) < float(cfg.node_period_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 511) * expressed.size) % expressed.size])
        current = int(storage.node_activation_period[child_row, node])
        proposal = _mutated_period(cfg, seed, 512, current)
        if proposal != current:
            storage.node_activation_period[child_row, node] = np.uint16(proposal)
            accounting.node_period_mutations += 1
            changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 520) < float(cfg.node_bias_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 521) * expressed.size) % expressed.size])
        current = float(storage.node_bias[child_row, node])
        proposal = _mutated_bias(cfg, seed, 522, current)
        if not np.isclose(proposal, current, rtol=0.0, atol=1.0e-8):
            storage.node_bias[child_row, node] = np.float32(proposal)
            accounting.node_bias_mutations += 1
            changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 500) < float(cfg.node_retention_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 501) * expressed.size) % expressed.size])
        storage.node_retention[child_row, node] = np.float32(
            _mutated_retention(
                cfg, seed, 502, float(storage.node_retention[child_row, node])
            )
        )
        accounting.node_retention_mutations += 1
        changed_fields += 1

    expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
    if expressed_edges.size and _draw(seed, 111) < float(cfg.edge_parameter_probability):
        edge = int(expressed_edges[int(_draw(seed, 112) * expressed_edges.size) % expressed_edges.size])
        storage.edge_forward_gate[child_row, edge] = np.float32(
            _nonzero_gate(cfg, seed, 113, float(storage.edge_forward_gate[child_row, edge]))
        )
        bandwidth = float(storage.edge_bandwidth[child_row, edge]) + float(cfg.bandwidth_mutation_std) * _signed_unit(seed, 115)
        bandwidth = float(np.clip(bandwidth, float(cfg.bandwidth_min), float(cfg.bandwidth_max)))
        storage.edge_bandwidth[child_row, edge] = np.float32(bandwidth)
        accounting.edge_parameter_mutations += 1
        changed_fields += 2

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size and _draw(seed, 116) < float(cfg.node_modulation_probability):
        node = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 117) * expressed.size) % expressed.size])
        storage.node_modulation_gate[child_row, node] = np.float32(
            _nonzero_gate(
                cfg, seed, 118, float(storage.node_modulation_gate[child_row, node])
            )
        )
        accounting.node_modulation_mutations += 1
        changed_fields += 1

    expressed = np.flatnonzero(storage.node_expressed[child_row])
    coeff = storage.node_structured_operation_field_readout_coeff
    if (
        expressed.size
        and coeff.shape[2] > 0
        and _draw(seed, 620)
        < float(cfg.node_structured_operation_field_readout_probability)
    ):
        node = (
            int(linked_node_host)
            if linked_node_host is not None
            else int(expressed[int(_draw(seed, 621) * expressed.size) % expressed.size])
        )
        coordinate = int(_draw(seed, 622) * coeff.shape[2]) % coeff.shape[2]
        coeff[child_row, node, coordinate] = np.float32(
            _nonzero_gate(
                cfg,
                seed,
                623,
                float(coeff[child_row, node, coordinate]),
            )
        )
        accounting.node_structured_operation_field_readout_mutations += 1
        changed_fields += 1

    # Neutralize now-invalid zero-delay edges after phase/node changes.
    for edge in np.flatnonzero(storage.edge_expressed[child_row]).tolist():
        source = int(storage.edge_source[child_row, edge])
        target = int(storage.edge_target[child_row, edge])
        valid = 0 <= source < storage.node_capacity and 0 <= target < storage.node_capacity
        valid = valid and bool(storage.node_expressed[child_row, source]) and bool(storage.node_expressed[child_row, target])
        if valid and int(storage.edge_delay[child_row, edge]) == 0:
            valid = int(storage.node_activation_phase[child_row, source]) < int(storage.node_activation_phase[child_row, target])
        if not valid:
            _disable_edge(storage, row=child_row, edge=int(edge))
            accounting.neutralized_edges += 1

    # Bound the phenotype without content/role ranking.
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    while expressed.size > int(cfg.max_expressed_nodes):
        victim_index = int(_draw(seed, 120 + int(expressed.size)) * expressed.size) % expressed.size
        victim = int(expressed[victim_index])
        removed = _disable_node(storage, row=child_row, node=victim)
        accounting.neutralized_nodes += 1
        accounting.neutralized_excess_nodes += 1
        accounting.neutralized_edges += removed
        expressed = np.flatnonzero(storage.node_expressed[child_row])
    expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
    while expressed_edges.size > int(cfg.max_expressed_edges):
        victim_index = int(_draw(seed, 180 + int(expressed_edges.size)) * expressed_edges.size) % expressed_edges.size
        victim = int(expressed_edges[victim_index])
        _disable_edge(storage, row=child_row, edge=victim)
        accounting.neutralized_edges += 1
        accounting.neutralized_excess_edges += 1
        expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])

    if changed_fields:
        accounting.mutated_births += 1
        accounting.birth_mutation_cost_units += int(cfg.birth_mutation_base_cost_units) + changed_fields * int(cfg.birth_mutation_per_field_cost_units)



def _mutate_feedback_ingress_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMFeedbackIngressAccounting,
    linked_node_host: int | None = None,
    identity_seed_override: int | None = None,
    force_outer_hit: bool = False,
) -> None:
    """Apply FB-I2 bounded identity-derived birth mutation to feedback paths."""
    cfg = storage.cfg.feedback_ingress.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
    )
    if not force_outer_hit and _draw(seed, 60) >= float(cfg.mutation_probability):
        return
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size == 0:
        return
    host = int(linked_node_host) if linked_node_host is not None else int(expressed[int(_draw(seed, 61) * expressed.size) % expressed.size])
    changed = False
    if _draw(seed, 62) < float(cfg.port_mutation_probability):
        feedback_width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)
        choices = int(feedback_width) + 1
        choice = int(_draw(seed, 63) * choices) % choices
        new_port = -1 if choice == int(feedback_width) else choice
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

def _mutate_feedback_plasticity_row(
    storage: SubjectVMStorage,
    *,
    parent_row: int,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    accounting: SubjectVMFeedbackPlasticityAccounting,
    linked_node_host: int | None = None,
    identity_seed_override: int | None = None,
    force_outer_hit: bool = False,
) -> None:
    """Mutate only generic local-eligibility participation at birth."""
    cfg = storage.cfg.feedback_plasticity.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
    )
    namespace = _MUTATION_NAMESPACE_FEEDBACK_PLASTICITY
    if not force_outer_hit and _draw(seed, 100, namespace=namespace) >= float(cfg.mutation_probability):
        return
    changed = False
    expressed_nodes = np.flatnonzero(storage.node_expressed[child_row])
    if expressed_nodes.size and _draw(seed, 101, namespace=namespace) < float(cfg.node_eligibility_probability):
        node = (
            int(linked_node_host)
            if linked_node_host is not None
            else int(
                expressed_nodes[
                    int(_draw(seed, 102, namespace=namespace) * expressed_nodes.size)
                    % expressed_nodes.size
                ]
            )
        )
        active = bool(storage.node_plasticity_flags[child_row, node] & np.uint8(1))
        if active and _draw(seed, 103, namespace=namespace) < float(cfg.disable_probability):
            storage.node_plasticity_flags[child_row, node] &= np.uint8(~1 & 0xFF)
            storage.node_eligibility_gate[child_row, node] = np.float32(0.0)
            storage.node_eligibility_temporal_mix[child_row, node] = np.float32(0.0)
            accounting.disabled_carriers += 1
        else:
            storage.node_plasticity_flags[child_row, node] |= np.uint8(1)
            storage.node_eligibility_gate[child_row, node] = np.float32(
                _nonzero_gate(
                    cfg, seed, 104, float(storage.node_eligibility_gate[child_row, node]),
                    namespace=namespace,
                )
            )
            if storage.cfg.eligibility.temporal_mix_clip > 0.0:
                mix = float(storage.node_eligibility_temporal_mix[child_row, node]) + float(cfg.gate_mutation_std) * _signed_unit(
                    seed, 105, namespace=namespace
                )
                storage.node_eligibility_temporal_mix[child_row, node] = np.float32(
                    np.clip(mix, -float(storage.cfg.eligibility.temporal_mix_clip), float(storage.cfg.eligibility.temporal_mix_clip))
                )
                accounting.node_temporal_mix_mutations += 1
        accounting.node_eligibility_mutations += 1
        changed = True
    expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
    if expressed_edges.size and _draw(seed, 106, namespace=namespace) < float(cfg.edge_eligibility_probability):
        edge = int(
            expressed_edges[
                int(_draw(seed, 107, namespace=namespace) * expressed_edges.size)
                % expressed_edges.size
            ]
        )
        active = bool(storage.plasticity_flags[child_row, edge] & np.uint8(1))
        if active and _draw(seed, 108, namespace=namespace) < float(cfg.disable_probability):
            storage.plasticity_flags[child_row, edge] &= np.uint8(~1 & 0xFF)
            storage.edge_eligibility_gate[child_row, edge] = np.float32(0.0)
            storage.edge_eligibility_temporal_mix[child_row, edge] = np.float32(0.0)
            accounting.disabled_carriers += 1
        else:
            storage.plasticity_flags[child_row, edge] |= np.uint8(1)
            storage.edge_eligibility_gate[child_row, edge] = np.float32(
                _nonzero_gate(
                    cfg, seed, 109, float(storage.edge_eligibility_gate[child_row, edge]),
                    namespace=namespace,
                )
            )
            if storage.cfg.eligibility.temporal_mix_clip > 0.0:
                mix = float(storage.edge_eligibility_temporal_mix[child_row, edge]) + float(cfg.gate_mutation_std) * _signed_unit(
                    seed, 110, namespace=namespace
                )
                storage.edge_eligibility_temporal_mix[child_row, edge] = np.float32(
                    np.clip(mix, -float(storage.cfg.eligibility.temporal_mix_clip), float(storage.cfg.eligibility.temporal_mix_clip))
                )
                accounting.edge_temporal_mix_mutations += 1
        accounting.edge_eligibility_mutations += 1
        changed = True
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
    identity_seed_override: int | None = None,
) -> None:
    cfg = storage.cfg.signal_projection.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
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


def _mutate_epistemic_readback_row(
    storage: SubjectVMStorage, *, parent_row: int, child_row: int,
    child_entity_id: int, child_subject_id: int,
    accounting: SubjectVMEpistemicReadbackAccounting,
    identity_seed_override: int | None = None,
) -> None:
    cfg = storage.cfg.epistemic_readback.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(
        storage, parent_row=parent_row, child_entity_id=child_entity_id,
        child_subject_id=child_subject_id, identity_seed_override=identity_seed_override,
    )
    ns = _MUTATION_NAMESPACE_EPISTEMIC_READBACK
    if _draw(seed, 1, namespace=ns) >= float(cfg.mutation_probability):
        return
    expressed = np.flatnonzero(storage.node_expressed[child_row])
    if expressed.size == 0:
        return
    active = np.flatnonzero(storage.node_expressed[child_row] & (storage.node_epistemic_query_port[child_row] >= 0))
    host = int(active[0]) if active.size else int(
        expressed[int(_draw(seed, 2, namespace=ns) * expressed.size) % expressed.size]
    )
    changed = False
    if _draw(seed, 3, namespace=ns) < float(cfg.port_mutation_probability):
        choices = int(storage.cfg.epistemic_readback.query_width) + 1
        choice = int(_draw(seed, 4, namespace=ns) * choices) % choices
        new_port = -1 if choice == int(storage.cfg.epistemic_readback.query_width) else choice
        storage.node_epistemic_query_port[child_row, host] = np.int16(new_port)
        if new_port < 0:
            storage.node_epistemic_query_gate[child_row, host] = np.float32(0.0)
        elif float(storage.node_epistemic_query_gate[child_row, host]) == 0.0:
            fallback = max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4)
            storage.node_epistemic_query_gate[child_row, host] = np.float32(
                np.clip(fallback, float(cfg.gate_min), float(cfg.gate_max))
            )
        accounting.port_mutations += 1
        changed = True
    if (
        int(storage.node_epistemic_query_port[child_row, host]) >= 0
        and _draw(seed, 5, namespace=ns) < float(cfg.query_gate_mutation_probability)
    ):
        proposal = float(storage.node_epistemic_query_gate[child_row, host]) + float(cfg.gate_mutation_std) * _signed_unit(seed, 6, namespace=ns)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1.0e-7:
            proposal = float(np.clip(max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4), float(cfg.gate_min), float(cfg.gate_max)))
        storage.node_epistemic_query_gate[child_row, host] = np.float32(proposal)
        accounting.query_gate_mutations += 1
        changed = True
    if _draw(seed, 7, namespace=ns) < float(cfg.request_gate_mutation_probability):
        proposal = float(storage.node_epistemic_request_gate[child_row, host]) + float(cfg.gate_mutation_std) * _signed_unit(seed, 8, namespace=ns)
        proposal = float(np.clip(proposal, float(cfg.gate_min), float(cfg.gate_max)))
        if abs(proposal) < 1.0e-7:
            proposal = float(np.clip(max(float(cfg.gate_mutation_std) * 0.5, 1.0e-4), float(cfg.gate_min), float(cfg.gate_max)))
        storage.node_epistemic_request_gate[child_row, host] = np.float32(proposal)
        accounting.request_gate_mutations += 1
        changed = True
    query_active = np.flatnonzero(storage.node_expressed[child_row] & (storage.node_epistemic_query_port[child_row] >= 0))
    for node in query_active[int(storage.cfg.epistemic_readback.max_query_paths):].tolist():
        storage.node_epistemic_query_port[child_row, node] = np.int16(-1)
        storage.node_epistemic_query_gate[child_row, node] = np.float32(0.0)
        changed = True
    request_active = np.flatnonzero(storage.node_expressed[child_row] & (storage.node_epistemic_request_gate[child_row] != 0.0))
    excess_request = request_active[int(storage.cfg.epistemic_readback.max_request_paths):]
    if excess_request.size:
        storage.node_epistemic_request_gate[child_row, excess_request] = np.float32(0.0)
        changed = True
    if changed:
        accounting.mutated_births += 1


def _mutate_signal_target_projection_row(
    storage: SubjectVMStorage, *, parent_row: int, child_row: int, child_entity_id: int, child_subject_id: int, accounting: SubjectVMSignalTargetProjectionAccounting, identity_seed_override: int | None = None,
) -> None:
    cfg = storage.cfg.signal_target_projection.evolution
    accounting.inherited_births += 1
    if not cfg.enabled:
        return
    seed = _resolved_birth_identity_seed(storage, parent_row=parent_row, child_entity_id=child_entity_id, child_subject_id=child_subject_id, identity_seed_override=identity_seed_override)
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
    topology_evolution_accounting: SubjectVMTopologyEvolutionAccounting | None = None,
    feedback_ingress_accounting: SubjectVMFeedbackIngressAccounting | None = None,
    feedback_plasticity_accounting: SubjectVMFeedbackPlasticityAccounting | None = None,
    signal_projection_accounting: SubjectVMSignalProjectionAccounting | None = None,
    epistemic_readback_accounting: SubjectVMEpistemicReadbackAccounting | None = None,
    signal_target_projection_accounting: SubjectVMSignalTargetProjectionAccounting | None = None,
    node_local_mutation_linkage_accounting: SubjectVMNodeLocalMutationLinkageAccounting | None = None,
) -> None:
    parents = np.asarray(parent_rows, dtype=np.int32)
    children = np.asarray(child_rows, dtype=np.int32)
    child_entities = np.asarray(child_entity_ids, dtype=np.uint64)
    child_subjects = np.asarray(child_subject_ids, dtype=np.uint64)
    storage.inherit_structure(parents, children, child_entities, child_subjects)
    mutate_birth_rows(
        storage, parent_rows=parents, child_rows=children, child_entity_ids=child_entities, child_subject_ids=child_subjects,
        mutation=mutation, accounting=accounting, topology_evolution_accounting=topology_evolution_accounting,
        feedback_ingress_accounting=feedback_ingress_accounting, feedback_plasticity_accounting=feedback_plasticity_accounting,
        signal_projection_accounting=signal_projection_accounting, epistemic_readback_accounting=epistemic_readback_accounting,
        signal_target_projection_accounting=signal_target_projection_accounting,
        node_local_mutation_linkage_accounting=node_local_mutation_linkage_accounting,
    )


def mutate_birth_rows(
    storage: SubjectVMStorage,
    *,
    parent_rows: np.ndarray,
    child_rows: np.ndarray,
    child_entity_ids: np.ndarray,
    child_subject_ids: np.ndarray,
    mutation: SubjectVMMutationPlan | None = None,
    mutation_identity_seeds: np.ndarray | None = None,
    accounting: SubjectVMThoughtEventRecallAccounting | None = None,
    topology_evolution_accounting: SubjectVMTopologyEvolutionAccounting | None = None,
    feedback_ingress_accounting: SubjectVMFeedbackIngressAccounting | None = None,
    feedback_plasticity_accounting: SubjectVMFeedbackPlasticityAccounting | None = None,
    signal_projection_accounting: SubjectVMSignalProjectionAccounting | None = None,
    epistemic_readback_accounting: SubjectVMEpistemicReadbackAccounting | None = None,
    signal_target_projection_accounting: SubjectVMSignalTargetProjectionAccounting | None = None,
    node_local_mutation_linkage_accounting: SubjectVMNodeLocalMutationLinkageAccounting | None = None,
) -> None:
    """Apply ordinary birth mutation to already-initialized child rows.

    ``mutation_identity_seeds`` is used only by the E2 recombinant path.  When
    absent, every owner uses the historical single-parent identity seed exactly.
    """
    evolution_cfg = storage.cfg.thought_event.recall.structure_evolution
    plan = mutation or SubjectVMMutationPlan(
        schema=(SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA if evolution_cfg.enabled else SUBJECT_VM_NO_MUTATION_SCHEMA)
    )
    if plan.schema not in {SUBJECT_VM_NO_MUTATION_SCHEMA, SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA}:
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
    if any(value.ndim != 1 for value in (parents, children, child_entities, child_subjects)):
        raise ValueError("Subject VM birth mutation arrays must be one-dimensional")
    if len({value.size for value in (parents, children, child_entities, child_subjects)}) != 1:
        raise ValueError("Subject VM birth mutation arrays must have the same length")
    if mutation_identity_seeds is None:
        identity_seeds: list[int | None] = [None] * int(parents.size)
    else:
        raw = np.asarray(mutation_identity_seeds)
        if raw.ndim != 1 or raw.size != parents.size or not np.issubdtype(raw.dtype, np.integer):
            raise ValueError("Subject VM mutation identity seeds must align with births")
        identity_seeds = [int(value) for value in raw.tolist()]

    linked_hosts: list[int | None] = [None] * int(parents.size)
    if storage.cfg.node_local_mutation_linkage.enabled:
        if node_local_mutation_linkage_accounting is None:
            raise ValueError("Subject VM node-local mutation linkage inheritance requires accounting")
        linked_hosts = [
            _linked_node_local_mutation_host(
                storage, parent_row=int(parent), child_row=int(child),
                child_entity_id=int(entity_id), child_subject_id=int(subject_id),
                accounting=node_local_mutation_linkage_accounting,
                identity_seed_override=identity_seed,
            )
            for parent, child, entity_id, subject_id, identity_seed in zip(
                parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), identity_seeds, strict=True
            )
        ]
    if storage.cfg.topology_evolution.enabled:
        if topology_evolution_accounting is None:
            raise ValueError("Subject VM topology evolution inheritance requires accounting")
        for parent, child, entity_id, subject_id, linked_host, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), linked_hosts, identity_seeds, strict=True):
            _mutate_topology_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=topology_evolution_accounting, linked_node_host=linked_host, identity_seed_override=identity_seed)
    if storage.cfg.feedback_ingress.enabled:
        if feedback_ingress_accounting is None:
            raise ValueError("Subject VM feedback ingress inheritance requires accounting")
        for parent, child, entity_id, subject_id, linked_host, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), linked_hosts, identity_seeds, strict=True):
            _mutate_feedback_ingress_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=feedback_ingress_accounting, linked_node_host=linked_host, identity_seed_override=identity_seed)
    if storage.cfg.feedback_plasticity.enabled:
        if feedback_plasticity_accounting is None:
            raise ValueError("Subject VM feedback plasticity inheritance requires accounting")
        for parent, child, entity_id, subject_id, linked_host, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), linked_hosts, identity_seeds, strict=True):
            _mutate_feedback_plasticity_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=feedback_plasticity_accounting, linked_node_host=linked_host, identity_seed_override=identity_seed)
    if storage.cfg.signal_projection.enabled:
        if signal_projection_accounting is None:
            raise ValueError("Subject VM signal projection inheritance requires accounting")
        for parent, child, entity_id, subject_id, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), identity_seeds, strict=True):
            _mutate_signal_projection_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=signal_projection_accounting, identity_seed_override=identity_seed)
    if storage.cfg.epistemic_readback.enabled:
        if epistemic_readback_accounting is None:
            raise ValueError("Subject VM epistemic readback inheritance requires accounting")
        for parent, child, entity_id, subject_id, linked_host, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), linked_hosts, identity_seeds, strict=True):
            _mutate_epistemic_readback_row(
                storage, parent_row=int(parent), child_row=int(child),
                child_entity_id=int(entity_id), child_subject_id=int(subject_id),
                accounting=epistemic_readback_accounting,
                identity_seed_override=identity_seed,
            )
    if storage.cfg.signal_target_projection.enabled:
        if signal_target_projection_accounting is None:
            raise ValueError("Subject VM signal target projection inheritance requires accounting")
        for parent, child, entity_id, subject_id, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), identity_seeds, strict=True):
            _mutate_signal_target_projection_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=signal_target_projection_accounting, identity_seed_override=identity_seed)
    if plan.schema == SUBJECT_VM_RECALL_STRUCTURE_MUTATION_SCHEMA:
        assert accounting is not None
        for parent, child, entity_id, subject_id, identity_seed in zip(parents.tolist(), children.tolist(), child_entities.tolist(), child_subjects.tolist(), identity_seeds, strict=True):
            _mutate_recall_structure_row(storage, parent_row=int(parent), child_row=int(child), child_entity_id=int(entity_id), child_subject_id=int(subject_id), accounting=accounting, identity_seed_override=identity_seed)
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
    "mutate_birth_rows",
    "release_dead_rows",
]
