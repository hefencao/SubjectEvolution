from pathlib import Path
import numpy as np

from se.experiments import subject_vm_original_attribution_cross_recoding_generalization_sg51 as sg51
from se.experiments import subject_vm_original_thought_attribution_sg38 as sg38


def test_sg51_contract_is_existing_network_only():
    p=sg51.Parameters(); p.validate(); audit=sg51.route_audit()
    assert p.seeds == (51001,51002)
    assert p.training_episodes == 48 and p.probe_draws == 24
    assert audit["new_prediction_layer"] is False
    assert audit["new_generalization_layer"] is False
    assert audit["new_topology_layer"] is False
    assert audit["learning_rule_changed"] is False
    assert audit["selection_claim"] is False


def test_sg51_cross_recoding_edge_alignment_flips_action_binding_exactly():
    learned=np.asarray([0.6,-0.2,0.3,-0.1],dtype=np.float32)
    for stage in (sg38.EARLY_STAGE,sg38.LATE_STAGE):
        a=sg51._alignment(learned,stage=stage,recoding="rest-contained")
        b=sg51._alignment(learned,stage=stage,recoding="signal-contained")
        assert abs(a+b) <= 1e-7


def test_sg51_route_audit_file_matches_runtime():
    import json
    raw=json.loads(Path("studies/d1z_subject_vm_original_attribution_cross_recoding_generalization_sg51_v1/route_audit.json").read_text())
    runtime=sg51.route_audit()
    for key in ("schema","status","parent_capability","new_prediction_layer","new_generalization_layer","new_topology_layer","learning_rule_changed","selection_claim"):
        assert raw[key] == runtime[key]
