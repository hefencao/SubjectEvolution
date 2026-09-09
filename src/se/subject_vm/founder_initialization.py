"""Role-neutral one-pass initialization of heritable SubjectVM founder structure."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .feedback_ingress import SubjectVMFeedbackIngressAccounting
from .feedback_plasticity import SubjectVMFeedbackPlasticityAccounting
from .lifecycle import (
    _mix64,
    _mutate_feedback_ingress_row,
    _mutate_feedback_plasticity_row,
    _mutate_topology_row,
)
from .storage import SubjectVMStorage
from .topology_evolution import SubjectVMTopologyEvolutionAccounting

_MASK64 = (1 << 64) - 1
_FOUNDER_INITIALIZATION_NAMESPACE = 0x464F554E44455231  # "FOUNDER1"


@dataclass
class SubjectVMFounderInitializationAccounting:
    """Initialization-only accounting, intentionally separate from birth mutation."""

    initialized_rows: int = 0
    nonempty_rows: int = 0
    topology_changed_rows: int = 0
    feedback_ingress_changed_rows: int = 0
    feedback_plasticity_changed_rows: int = 0
    node_expression_initializations: int = 0
    edge_expression_initializations: int = 0
    feedback_path_initializations: int = 0
    node_eligibility_initializations: int = 0
    edge_eligibility_initializations: int = 0
    structured_operation_field_initializations: int = 0


def _founder_identity_seed(*, run_seed: int, entity_id: int, subject_id: int) -> int:
    """Stable run+owner identity seed isolated from ordinary birth mutation streams."""

    return _mix64(
        _mix64(int(run_seed))
        ^ _mix64(int(entity_id))
        ^ _mix64(int(subject_id) << 1)
        ^ _mix64(_FOUNDER_INITIALIZATION_NAMESPACE)
    ) & _MASK64


def initialize_founder_structures(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    run_seed: int,
) -> SubjectVMFounderInitializationAccounting:
    """Apply one t=0 genesis pass using existing generic owner proposal domains.

    The caller must already have initialized stable SubjectVM owner rows.  This
    function skips only the three admitted owners' outer birth-hit gates.  It
    does not call ordinary inheritance, does not mutate acquired state, and
    does not touch the runtime's ordinary birth-mutation accounting objects.
    """

    normalized = np.asarray(rows, dtype=np.int32)
    entities = np.asarray(entity_ids, dtype=np.uint64)
    subjects = np.asarray(subject_ids, dtype=np.uint64)
    if any(value.ndim != 1 for value in (normalized, entities, subjects)):
        raise ValueError("SubjectVM founder initialization arrays must be one-dimensional")
    if entities.shape != normalized.shape or subjects.shape != normalized.shape:
        raise ValueError("SubjectVM founder initialization owner arrays must align")
    if normalized.size and (
        np.any(entities == 0)
        or np.any(subjects == 0)
        or not np.array_equal(storage.owner_entity_id[normalized], entities)
        or not np.array_equal(storage.owner_subject_id[normalized], subjects)
    ):
        raise ValueError("SubjectVM founder initialization requires current positive stable owners")

    topology = SubjectVMTopologyEvolutionAccounting()
    feedback = SubjectVMFeedbackIngressAccounting()
    plasticity = SubjectVMFeedbackPlasticityAccounting()

    for row, entity_id, subject_id in zip(
        normalized.tolist(), entities.tolist(), subjects.tolist(), strict=True
    ):
        seed = _founder_identity_seed(
            run_seed=int(run_seed), entity_id=int(entity_id), subject_id=int(subject_id)
        )
        if storage.cfg.topology_evolution.enabled:
            _mutate_topology_row(
                storage,
                parent_row=int(row),
                child_row=int(row),
                child_entity_id=int(entity_id),
                child_subject_id=int(subject_id),
                accounting=topology,
                identity_seed_override=seed,
                force_outer_hit=True,
            )
        if storage.cfg.feedback_ingress.evolution.enabled:
            _mutate_feedback_ingress_row(
                storage,
                parent_row=int(row),
                child_row=int(row),
                child_entity_id=int(entity_id),
                child_subject_id=int(subject_id),
                accounting=feedback,
                identity_seed_override=seed,
                force_outer_hit=True,
            )
        if storage.cfg.feedback_plasticity.evolution.enabled:
            _mutate_feedback_plasticity_row(
                storage,
                parent_row=int(row),
                child_row=int(row),
                child_entity_id=int(entity_id),
                child_subject_id=int(subject_id),
                accounting=plasticity,
                identity_seed_override=seed,
                force_outer_hit=True,
            )

    storage.validate_internal()
    nonempty = (
        np.any(storage.node_expressed[normalized], axis=1)
        | np.any(storage.edge_expressed[normalized], axis=1)
        if normalized.size
        else np.zeros(0, dtype=bool)
    )
    return SubjectVMFounderInitializationAccounting(
        initialized_rows=int(normalized.size),
        nonempty_rows=int(np.count_nonzero(nonempty)),
        topology_changed_rows=int(topology.mutated_births),
        feedback_ingress_changed_rows=int(feedback.mutated_births),
        feedback_plasticity_changed_rows=int(plasticity.mutated_births),
        node_expression_initializations=int(topology.node_expression_mutations),
        edge_expression_initializations=int(topology.edge_expression_mutations),
        feedback_path_initializations=int(feedback.port_mutations),
        node_eligibility_initializations=int(plasticity.node_eligibility_mutations),
        edge_eligibility_initializations=int(plasticity.edge_eligibility_mutations),
        structured_operation_field_initializations=int(
            topology.node_structured_operation_field_readout_mutations
        ),
    )


__all__ = [
    "SubjectVMFounderInitializationAccounting",
    "initialize_founder_structures",
]
