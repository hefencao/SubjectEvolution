"""Read-only P0 audit for reusable Subject VM prediction storage ownership.

This module does not implement prediction.  It machine-checks the current
unified graph storage/lifecycle facts that P0 is allowed to reuse, and records
which owners are genuinely absent before P1 shared-runtime work begins.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from se.subject_vm.storage import SubjectVMStorage

SCHEMA = "se-subject-vm-prediction-p0-storage-audit-v1"


@dataclass(frozen=True)
class PredictionP0StorageAudit:
    schema: str
    node_state_checkpointed: bool
    node_state_inherited_at_birth: bool
    learned_node_delta_checkpointed: bool
    learned_edge_delta_checkpointed: bool
    learned_node_delta_inherited_at_birth: bool
    learned_edge_delta_inherited_at_birth: bool
    explicit_prediction_port_present: bool
    explicit_prediction_commitment_present: bool
    explicit_prediction_error_owner_present: bool
    action_output_port_must_not_be_reused: bool
    communication_target_port_must_not_be_reused: bool
    realized_feedback_fact_must_not_be_prediction_buffer: bool
    p1_shared_runtime_substrate_required: bool


def audit_prediction_p0_storage() -> dict[str, Any]:
    structural = set(SubjectVMStorage.structural_array_names())
    snapshot = set(SubjectVMStorage.snapshot_array_names())
    # Birth inheritance is exactly structural_array_names(); initialize_rows /
    # clear_rows reset dynamic state before inherit_structure copies structure.
    result = PredictionP0StorageAudit(
        schema=SCHEMA,
        node_state_checkpointed="node_state" in snapshot,
        node_state_inherited_at_birth="node_state" in structural,
        learned_node_delta_checkpointed="node_learned_bias_delta" in snapshot,
        learned_edge_delta_checkpointed="edge_learned_forward_gate_delta" in snapshot,
        learned_node_delta_inherited_at_birth="node_learned_bias_delta" in structural,
        learned_edge_delta_inherited_at_birth="edge_learned_forward_gate_delta" in structural,
        explicit_prediction_port_present=any(name.startswith("node_prediction_") for name in structural | snapshot),
        explicit_prediction_commitment_present=any(
            "prediction_commit" in name for name in structural | snapshot
        ),
        explicit_prediction_error_owner_present=any(
            "prediction_error" in name for name in structural | snapshot
        ),
        action_output_port_must_not_be_reused=True,
        communication_target_port_must_not_be_reused=True,
        realized_feedback_fact_must_not_be_prediction_buffer=True,
        p1_shared_runtime_substrate_required=True,
    )
    return asdict(result)


__all__ = ["PredictionP0StorageAudit", "SCHEMA", "audit_prediction_p0_storage"]
