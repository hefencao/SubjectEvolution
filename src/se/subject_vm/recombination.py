"""Pure fixed-locus two-parent SubjectVM structural recombination.

E1 is intentionally not wired into Simulation births.  The component composes
whole structural node/edge alleles from two valid same-config parents, resets
all newborn dynamic state through normal storage initialization, then applies a
content-free mechanical compatibility compiler.  Every destructive compiler
operation is reported as recombination load; there is no retry-until-valid.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import numpy as np

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    CanonicalTwoParentage,
    FixedLocusRecombinationConfig,
    canonicalize_two_parentage,
    fixed_locus_origin_mask,
    fixed_locus_priority,
    validate_fixed_locus_recombination_config,
)

from .storage import ACTIVATION_PHASE_MASK, SubjectVMStorage


SUBJECT_VM_RECOMBINATION_SCHEMA = FIXED_LOCUS_RECOMBINATION_SCHEMA
_NODE_ORIGIN_NAMESPACE = 0x4E4F44454F524947  # "NODEORIG"
_EDGE_ORIGIN_NAMESPACE = 0x454447454F524947  # "EDGEORIG"
_NODE_BOUND_NAMESPACE = 0x4E4F4445424F554E  # "NODEBOUN"
_EDGE_BOUND_NAMESPACE = 0x45444745424F554E  # "EDGEBOUN"
_RECALL_PATH_NAMESPACE = 0x524543414C4C5041  # "RECALLPA"
_FEEDBACK_PATH_NAMESPACE = 0x464545444241434B  # "FEEDBACK"
_SIGNAL_PATH_NAMESPACE = 0x5349474E414C5041  # "SIGNALPA"
_TARGET_PATH_NAMESPACE = 0x5441524745545041  # "TARGETPA"
_PREDICTION_PATH_NAMESPACE = 0x5052454449435450  # "PREDICTP"


@dataclass(frozen=True)
class SubjectVMRecombinationLoad:
    neutralized_excess_nodes: int = 0
    neutralized_incident_edges: int = 0
    neutralized_invalid_endpoint_edges: int = 0
    neutralized_zero_delay_phase_edges: int = 0
    neutralized_excess_edges: int = 0
    neutralized_recall_paths: int = 0
    neutralized_feedback_paths: int = 0
    neutralized_signal_paths: int = 0
    neutralized_target_paths: int = 0
    neutralized_prediction_paths: int = 0

    @property
    def neutralized_edges(self) -> int:
        return int(
            self.neutralized_incident_edges
            + self.neutralized_invalid_endpoint_edges
            + self.neutralized_zero_delay_phase_edges
            + self.neutralized_excess_edges
        )

    @property
    def neutralized_paths(self) -> int:
        return int(
            self.neutralized_recall_paths
            + self.neutralized_feedback_paths
            + self.neutralized_signal_paths
            + self.neutralized_target_paths
            + self.neutralized_prediction_paths
        )

    @property
    def total_neutralizations(self) -> int:
        return int(self.neutralized_excess_nodes + self.neutralized_edges + self.neutralized_paths)


@dataclass
class SubjectVMRecombinationAccounting:
    recombinant_births: int = 0
    neutralized_excess_nodes: int = 0
    neutralized_incident_edges: int = 0
    neutralized_invalid_endpoint_edges: int = 0
    neutralized_zero_delay_phase_edges: int = 0
    neutralized_excess_edges: int = 0
    neutralized_recall_paths: int = 0
    neutralized_feedback_paths: int = 0
    neutralized_signal_paths: int = 0
    neutralized_target_paths: int = 0
    neutralized_prediction_paths: int = 0

    def record(self, load: SubjectVMRecombinationLoad) -> None:
        self.recombinant_births += 1
        for name in (
            "neutralized_excess_nodes",
            "neutralized_incident_edges",
            "neutralized_invalid_endpoint_edges",
            "neutralized_zero_delay_phase_edges",
            "neutralized_excess_edges",
            "neutralized_recall_paths",
            "neutralized_feedback_paths",
            "neutralized_signal_paths",
            "neutralized_target_paths",
            "neutralized_prediction_paths",
        ):
            setattr(self, name, int(getattr(self, name)) + int(getattr(load, name)))

    @property
    def total_neutralizations(self) -> int:
        return int(
            self.neutralized_excess_nodes
            + self.neutralized_incident_edges
            + self.neutralized_invalid_endpoint_edges
            + self.neutralized_zero_delay_phase_edges
            + self.neutralized_excess_edges
            + self.neutralized_recall_paths
            + self.neutralized_feedback_paths
            + self.neutralized_signal_paths
            + self.neutralized_target_paths
            + self.neutralized_prediction_paths
        )


@dataclass(frozen=True)
class SubjectVMFixedLocusRecombination:
    schema: str
    child_row: int
    child_entity_id: int
    child_subject_id: int
    parentage: CanonicalTwoParentage
    node_origin_parent_index: np.ndarray
    edge_origin_parent_index: np.ndarray
    load: SubjectVMRecombinationLoad

    def provenance_dict(self) -> dict[str, object]:
        return {
            "schema": self.schema,
            "child_row": int(self.child_row),
            "child_entity_id": int(self.child_entity_id),
            "child_subject_id": int(self.child_subject_id),
            "canonical_parent_entity_ids": [int(p.entity_id) for p in self.parentage.parents],
            "canonical_parent_subject_ids": [int(p.subject_id) for p in self.parentage.parents],
            "node_origin_parent_index": self.node_origin_parent_index.astype(int).tolist(),
            "edge_origin_parent_index": self.edge_origin_parent_index.astype(int).tolist(),
            "recombination_load": asdict(self.load),
            "total_neutralizations": int(self.load.total_neutralizations),
        }


def _normalize_parent_row(storage: SubjectVMStorage, row: int) -> int:
    value = int(row)
    if value < 0 or value >= storage.entity_capacity:
        raise ValueError("SubjectVM recombination parent row is outside storage capacity")
    if not bool(storage.occupied[value]):
        raise ValueError("SubjectVM recombination requires occupied parent rows")
    return value


def _normalize_child_row(storage: SubjectVMStorage, row: int) -> int:
    value = int(row)
    if value < 0 or value >= storage.entity_capacity:
        raise ValueError("SubjectVM recombination child row is outside storage capacity")
    if bool(storage.occupied[value]):
        raise ValueError("SubjectVM recombination requires an empty child row")
    return value


def _check_compatible_storages(
    parent_a: SubjectVMStorage,
    parent_b: SubjectVMStorage,
    child: SubjectVMStorage,
) -> None:
    if parent_a.cfg != parent_b.cfg or parent_a.cfg != child.cfg:
        raise ValueError("two-parent SubjectVM recombination requires exact same config")
    if (
        parent_a.node_capacity != parent_b.node_capacity
        or parent_a.node_capacity != child.node_capacity
        or parent_a.edge_capacity != parent_b.edge_capacity
        or parent_a.edge_capacity != child.edge_capacity
    ):
        raise ValueError("two-parent SubjectVM recombination requires identical fixed-locus capacity")


def _copy_whole_locus_alleles(
    *,
    names: tuple[str, ...],
    canonical_parents: tuple[tuple[SubjectVMStorage, int], tuple[SubjectVMStorage, int]],
    child_storage: SubjectVMStorage,
    child_row: int,
    origins: np.ndarray,
) -> None:
    from_second = origins.astype(bool)
    for name in names:
        destination = getattr(child_storage, name)[child_row]
        first = getattr(canonical_parents[0][0], name)[canonical_parents[0][1]]
        second = getattr(canonical_parents[1][0], name)[canonical_parents[1][1]]
        destination[~from_second] = first[~from_second]
        destination[from_second] = second[from_second]


def _neutralize_edge(storage: SubjectVMStorage, *, row: int, edge: int) -> None:
    storage.edge_expressed[row, edge] = False
    storage.edge_source[row, edge] = np.int32(-1)
    storage.edge_target[row, edge] = np.int32(-1)
    storage.edge_forward_gate[row, edge] = np.float32(0.0)
    storage.edge_learned_forward_gate_delta[row, edge] = np.float32(0.0)
    storage.edge_delay[row, edge] = np.uint16(0)
    storage.edge_bandwidth[row, edge] = np.float32(0.0)
    storage.edge_phase_mask[row, edge] = np.uint8(0)
    storage.edge_eligibility_gate[row, edge] = np.float32(0.0)
    storage.edge_eligibility_temporal_mix[row, edge] = np.float32(0.0)
    storage.edge_policy_eligibility_value[row, edge] = np.float32(0.0)
    storage.edge_policy_eligibility_fast_value[row, edge] = np.float32(0.0)
    storage.edge_policy_eligibility_age[row, edge] = np.uint16(0)
    storage.eligibility_value[row, edge] = np.float32(0.0)
    storage.eligibility_fast_value[row, edge] = np.float32(0.0)
    storage.eligibility_age[row, edge] = np.uint16(0)
    storage.plasticity_flags[row, edge] = np.uint8(0)


def _neutralize_node(storage: SubjectVMStorage, *, row: int, node: int) -> int:
    incident = np.flatnonzero(
        storage.edge_expressed[row]
        & ((storage.edge_source[row] == node) | (storage.edge_target[row] == node))
    )
    for edge in incident.tolist():
        _neutralize_edge(storage, row=row, edge=int(edge))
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
        ("node_target_port", "node_target_gate"),
        ("node_prediction_port", "node_prediction_gate"),
        ("node_recall_port", "node_recall_gate"),
        ("node_feedback_port", "node_feedback_gate"),
    ):
        getattr(storage, port_name)[row, node] = np.int16(-1)
        getattr(storage, gate_name)[row, node] = np.float32(0.0)
    storage.node_eligibility_gate[row, node] = np.float32(0.0)
    storage.node_eligibility_temporal_mix[row, node] = np.float32(0.0)
    storage.node_eligibility_value[row, node] = np.float32(0.0)
    storage.node_eligibility_fast_value[row, node] = np.float32(0.0)
    storage.node_eligibility_age[row, node] = np.uint16(0)
    storage.node_policy_eligibility_value[row, node] = np.float32(0.0)
    storage.node_policy_eligibility_fast_value[row, node] = np.float32(0.0)
    storage.node_policy_eligibility_age[row, node] = np.uint16(0)
    storage.node_plasticity_flags[row, node] = np.uint8(0)
    return int(incident.size)


def _priority_sorted_loci(
    storage: SubjectVMStorage,
    *,
    row: int,
    loci: np.ndarray,
    ids: np.ndarray,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
    namespace: int,
) -> list[int]:
    del storage, row  # Keep the contract explicit: priority never reads locus content.
    return sorted(
        (int(index) for index in np.asarray(loci, dtype=np.int32).tolist()),
        key=lambda index: (
            fixed_locus_priority(
                run_seed=run_seed,
                child_entity_id=child_entity_id,
                child_subject_id=child_subject_id,
                stable_locus_id=int(ids[index]),
                namespace=namespace,
            ),
            int(ids[index]),
        ),
    )


def _neutralize_excess_paths(
    storage: SubjectVMStorage,
    *,
    row: int,
    active: np.ndarray,
    limit: int,
    port_name: str,
    gate_name: str,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
    namespace: int,
) -> int:
    active = np.asarray(active, dtype=np.int32)
    maximum = int(limit)
    if maximum < 0:
        raise ValueError("SubjectVM recombination path bound must be non-negative")
    if int(active.size) <= maximum:
        return 0
    ordered = _priority_sorted_loci(
        storage,
        row=row,
        loci=active,
        ids=storage.node_id[row],
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
        namespace=namespace,
    )
    for node in ordered[maximum:]:
        getattr(storage, port_name)[row, node] = np.int16(-1)
        getattr(storage, gate_name)[row, node] = np.float32(0.0)
    return int(len(ordered) - maximum)


def compile_recombined_subject_vm_structure(
    storage: SubjectVMStorage,
    *,
    row: int,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
) -> SubjectVMRecombinationLoad:
    """Mechanically bound one recombinant row without reading task semantics."""
    counts = {
        "neutralized_excess_nodes": 0,
        "neutralized_incident_edges": 0,
        "neutralized_invalid_endpoint_edges": 0,
        "neutralized_zero_delay_phase_edges": 0,
        "neutralized_excess_edges": 0,
        "neutralized_recall_paths": 0,
        "neutralized_feedback_paths": 0,
        "neutralized_signal_paths": 0,
        "neutralized_target_paths": 0,
        "neutralized_prediction_paths": 0,
    }
    cfg = storage.cfg
    child_row = int(row)

    if cfg.topology_evolution.enabled:
        expressed_nodes = np.flatnonzero(storage.node_expressed[child_row])
        node_limit = int(cfg.topology_evolution.max_expressed_nodes)
        if expressed_nodes.size > node_limit:
            ordered = _priority_sorted_loci(
                storage,
                row=child_row,
                loci=expressed_nodes,
                ids=storage.node_id[child_row],
                run_seed=run_seed,
                child_entity_id=child_entity_id,
                child_subject_id=child_subject_id,
                namespace=_NODE_BOUND_NAMESPACE,
            )
            for node in ordered[node_limit:]:
                counts["neutralized_incident_edges"] += _neutralize_node(
                    storage, row=child_row, node=node
                )
                counts["neutralized_excess_nodes"] += 1

    for edge in np.flatnonzero(storage.edge_expressed[child_row]).tolist():
        source = int(storage.edge_source[child_row, edge])
        target = int(storage.edge_target[child_row, edge])
        valid_endpoint = (
            0 <= source < storage.node_capacity
            and 0 <= target < storage.node_capacity
            and bool(storage.node_expressed[child_row, source])
            and bool(storage.node_expressed[child_row, target])
        )
        if not valid_endpoint:
            _neutralize_edge(storage, row=child_row, edge=int(edge))
            counts["neutralized_invalid_endpoint_edges"] += 1
            continue
        if (
            int(storage.edge_delay[child_row, edge]) == 0
            and int(storage.node_activation_phase[child_row, source])
            >= int(storage.node_activation_phase[child_row, target])
        ):
            _neutralize_edge(storage, row=child_row, edge=int(edge))
            counts["neutralized_zero_delay_phase_edges"] += 1

    if cfg.topology_evolution.enabled:
        expressed_edges = np.flatnonzero(storage.edge_expressed[child_row])
        edge_limit = int(cfg.topology_evolution.max_expressed_edges)
        if expressed_edges.size > edge_limit:
            ordered = _priority_sorted_loci(
                storage,
                row=child_row,
                loci=expressed_edges,
                ids=storage.edge_id[child_row],
                run_seed=run_seed,
                child_entity_id=child_entity_id,
                child_subject_id=child_subject_id,
                namespace=_EDGE_BOUND_NAMESPACE,
            )
            for edge in ordered[edge_limit:]:
                _neutralize_edge(storage, row=child_row, edge=edge)
                counts["neutralized_excess_edges"] += 1

    if cfg.thought_event_recall_enabled:
        counts["neutralized_recall_paths"] = _neutralize_excess_paths(
            storage,
            row=child_row,
            active=np.flatnonzero(
                storage.node_expressed[child_row]
                & (storage.node_recall_port[child_row] >= 0)
            ),
            limit=int(cfg.thought_event.recall.max_ingress_paths),
            port_name="node_recall_port",
            gate_name="node_recall_gate",
            run_seed=run_seed,
            child_entity_id=child_entity_id,
            child_subject_id=child_subject_id,
            namespace=_RECALL_PATH_NAMESPACE,
        )
    if cfg.feedback_ingress.enabled:
        counts["neutralized_feedback_paths"] = _neutralize_excess_paths(
            storage,
            row=child_row,
            active=np.flatnonzero(
                storage.node_expressed[child_row]
                & (storage.node_feedback_port[child_row] >= 0)
            ),
            limit=int(cfg.feedback_ingress.max_ingress_paths),
            port_name="node_feedback_port",
            gate_name="node_feedback_gate",
            run_seed=run_seed,
            child_entity_id=child_entity_id,
            child_subject_id=child_subject_id,
            namespace=_FEEDBACK_PATH_NAMESPACE,
        )
    if cfg.signal_projection.enabled:
        counts["neutralized_signal_paths"] = _neutralize_excess_paths(
            storage,
            row=child_row,
            active=np.flatnonzero(storage.node_signal_port[child_row] >= 0),
            limit=int(cfg.signal_projection.max_active_paths),
            port_name="node_signal_port",
            gate_name="node_signal_gate",
            run_seed=run_seed,
            child_entity_id=child_entity_id,
            child_subject_id=child_subject_id,
            namespace=_SIGNAL_PATH_NAMESPACE,
        )
    if cfg.signal_target_projection.enabled:
        counts["neutralized_target_paths"] = _neutralize_excess_paths(
            storage,
            row=child_row,
            active=np.flatnonzero(
                storage.node_expressed[child_row]
                & (storage.node_target_port[child_row] >= 0)
            ),
            limit=int(cfg.signal_target_projection.max_active_paths),
            port_name="node_target_port",
            gate_name="node_target_gate",
            run_seed=run_seed,
            child_entity_id=child_entity_id,
            child_subject_id=child_subject_id,
            namespace=_TARGET_PATH_NAMESPACE,
        )
    if cfg.prediction.enabled:
        counts["neutralized_prediction_paths"] = _neutralize_excess_paths(
            storage,
            row=child_row,
            active=np.flatnonzero(
                storage.node_expressed[child_row]
                & (storage.node_prediction_port[child_row] >= 0)
                & (storage.node_prediction_gate[child_row] != 0.0)
            ),
            limit=int(cfg.prediction.max_active_paths),
            port_name="node_prediction_port",
            gate_name="node_prediction_gate",
            run_seed=run_seed,
            child_entity_id=child_entity_id,
            child_subject_id=child_subject_id,
            namespace=_PREDICTION_PATH_NAMESPACE,
        )

    storage.validate_internal()
    return SubjectVMRecombinationLoad(**counts)


def subject_vm_fixed_locus_origin_masks(
    *,
    cfg: FixedLocusRecombinationConfig,
    parentage: CanonicalTwoParentage,
    run_seed: int,
    child_entity_id: int,
    child_subject_id: int,
    node_count: int,
    edge_count: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Return the historical canonical-parent origin masks without composing a child."""
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus SubjectVM recombination is disabled")
    nodes = fixed_locus_origin_mask(
        cfg=cfg, parentage=parentage, run_seed=run_seed,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
        locus_count=int(node_count), namespace=_NODE_ORIGIN_NAMESPACE,
    )
    edges = fixed_locus_origin_mask(
        cfg=cfg, parentage=parentage, run_seed=run_seed,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
        locus_count=int(edge_count), namespace=_EDGE_ORIGIN_NAMESPACE,
    )
    return nodes, edges


def _validated_origin_override(
    value: np.ndarray | None, *, default: np.ndarray, expected_count: int, name: str
) -> np.ndarray:
    if value is None:
        return default
    result = np.asarray(value, dtype=np.uint8)
    if result.shape != (int(expected_count),):
        raise ValueError(f"SubjectVM {name} origin override has wrong shape")
    if np.any(result > 1):
        raise ValueError(f"SubjectVM {name} origin override must contain canonical parent indices")
    return result.copy()


def recombine_subject_vm_fixed_loci(
    *,
    cfg: FixedLocusRecombinationConfig,
    parent_a_storage: SubjectVMStorage,
    parent_a_row: int,
    parent_b_storage: SubjectVMStorage,
    parent_b_row: int,
    child_storage: SubjectVMStorage,
    child_row: int,
    child_entity_id: int,
    child_subject_id: int,
    run_seed: int,
    node_origin_parent_index: np.ndarray | None = None,
    edge_origin_parent_index: np.ndarray | None = None,
) -> SubjectVMFixedLocusRecombination:
    """Compose and mechanically compile one same-config two-parent graph child."""
    validate_fixed_locus_recombination_config(cfg)
    if not cfg.enabled:
        raise RuntimeError("fixed-locus SubjectVM recombination is disabled")
    _check_compatible_storages(parent_a_storage, parent_b_storage, child_storage)
    a_row = _normalize_parent_row(parent_a_storage, parent_a_row)
    b_row = _normalize_parent_row(parent_b_storage, parent_b_row)
    c_row = _normalize_child_row(child_storage, child_row)
    if parent_a_storage is child_storage and a_row == c_row:
        raise ValueError("SubjectVM recombinant child cannot overwrite parent A")
    if parent_b_storage is child_storage and b_row == c_row:
        raise ValueError("SubjectVM recombinant child cannot overwrite parent B")
    if parent_a_storage is parent_b_storage and a_row == b_row:
        raise ValueError("two-parent SubjectVM recombination requires distinct parent rows")

    parent_a_storage.validate_internal()
    if parent_b_storage is not parent_a_storage:
        parent_b_storage.validate_internal()

    a_entity = int(parent_a_storage.owner_entity_id[a_row])
    a_subject = int(parent_a_storage.owner_subject_id[a_row])
    b_entity = int(parent_b_storage.owner_entity_id[b_row])
    b_subject = int(parent_b_storage.owner_subject_id[b_row])
    parentage = canonicalize_two_parentage(
        parent_a_entity_id=a_entity,
        parent_a_subject_id=a_subject,
        parent_b_entity_id=b_entity,
        parent_b_subject_id=b_subject,
    )
    caller = ((parent_a_storage, a_row), (parent_b_storage, b_row))
    canonical_parents = (
        caller[parentage.canonical_to_caller[0]],
        caller[parentage.canonical_to_caller[1]],
    )

    default_node_origins, default_edge_origins = subject_vm_fixed_locus_origin_masks(
        cfg=cfg, parentage=parentage, run_seed=run_seed,
        child_entity_id=child_entity_id, child_subject_id=child_subject_id,
        node_count=child_storage.node_capacity, edge_count=child_storage.edge_capacity,
    )
    node_origins = _validated_origin_override(
        node_origin_parent_index, default=default_node_origins,
        expected_count=child_storage.node_capacity, name="node",
    )
    edge_origins = _validated_origin_override(
        edge_origin_parent_index, default=default_edge_origins,
        expected_count=child_storage.edge_capacity, name="edge",
    )

    child_storage.initialize_rows(
        np.asarray([c_row], dtype=np.int32),
        np.asarray([child_entity_id], dtype=np.uint64),
        np.asarray([child_subject_id], dtype=np.uint64),
    )
    _copy_whole_locus_alleles(
        names=child_storage.node_structural_array_names(),
        canonical_parents=canonical_parents,
        child_storage=child_storage,
        child_row=c_row,
        origins=node_origins,
    )
    _copy_whole_locus_alleles(
        names=child_storage.edge_structural_array_names(),
        canonical_parents=canonical_parents,
        child_storage=child_storage,
        child_row=c_row,
        origins=edge_origins,
    )
    load = compile_recombined_subject_vm_structure(
        child_storage,
        row=c_row,
        run_seed=run_seed,
        child_entity_id=child_entity_id,
        child_subject_id=child_subject_id,
    )
    return SubjectVMFixedLocusRecombination(
        schema=SUBJECT_VM_RECOMBINATION_SCHEMA,
        child_row=c_row,
        child_entity_id=int(child_entity_id),
        child_subject_id=int(child_subject_id),
        parentage=parentage,
        node_origin_parent_index=node_origins.copy(),
        edge_origin_parent_index=edge_origins.copy(),
        load=load,
    )


__all__ = [
    "SUBJECT_VM_RECOMBINATION_SCHEMA",
    "SubjectVMFixedLocusRecombination",
    "SubjectVMRecombinationLoad",
    "SubjectVMRecombinationAccounting",
    "compile_recombined_subject_vm_structure",
    "subject_vm_fixed_locus_origin_masks",
    "recombine_subject_vm_fixed_loci",
]
