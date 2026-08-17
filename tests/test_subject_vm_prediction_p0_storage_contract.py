import json
from pathlib import Path

from se.analysis.subject_vm_prediction_p0_storage_audit import audit_prediction_p0_storage


def test_p0_storage_audit_reuses_dynamic_state_without_inheriting_acquired_content():
    audit = audit_prediction_p0_storage()
    assert audit["node_state_checkpointed"] is True
    assert audit["node_state_inherited_at_birth"] is False
    assert audit["learned_node_delta_checkpointed"] is True
    assert audit["learned_edge_delta_checkpointed"] is True
    assert audit["learned_node_delta_inherited_at_birth"] is False
    assert audit["learned_edge_delta_inherited_at_birth"] is False


def test_p0_storage_audit_detects_p1_prediction_port_without_reusing_other_ports():
    audit = audit_prediction_p0_storage()
    # P0 is a historical frozen contract; the live storage audit now observes
    # the explicit P1 structural readout while commitment/error remain dynamic sidecar owners.
    assert audit["explicit_prediction_port_present"] is True
    assert audit["explicit_prediction_commitment_present"] is False
    assert audit["explicit_prediction_error_owner_present"] is False
    assert audit["action_output_port_must_not_be_reused"] is True
    assert audit["communication_target_port_must_not_be_reused"] is True
    assert audit["realized_feedback_fact_must_not_be_prediction_buffer"] is True
    assert audit["p1_shared_runtime_substrate_required"] is True


def test_p0_machine_contract_keeps_prediction_value_free_and_topology_parked():
    contract = json.loads(Path("studies/d1z_subject_vm_prediction_generalization_topology_p0_v1/storage_contract.json").read_text())
    assert contract["status"] == "P0-OWNERSHIP-STORAGE-CONTRACT-FROZEN"
    assert contract["unified_subject_graph_only"] is True
    assert contract["prediction_owns_action_residual"] is False
    assert contract["objective_fact_is_reward"] is False
    assert contract["prediction_error_scalarized_reward"] is False
    assert contract["p1_fixed_topology_boundary"]["topology_evolution_enabled"] is False
    assert contract["next_stage"].startswith("P1 shared-runtime implementation")
