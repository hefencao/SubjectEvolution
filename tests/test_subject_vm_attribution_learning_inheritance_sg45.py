import json
from pathlib import Path
from se.experiments.subject_vm_attribution_learning_inheritance_route_sg45 import build_audit
from se.experiments.subject_vm_attribution_learning_inheritance_sg45 import Parameters,_opposite

def test_sg45_route_audit_authorizes_non_lamarckian_bridge_only():
    d=build_audit(); assert d['status']=='ROUTE-AUTHORIZED-NONLAMARCKIAN-ATTRIBUTION-LEARNING-INHERITANCE-BRIDGE'
    assert d['route_decision']['learned_content_direct_genetic_copy_allowed'] is False
    assert d['route_decision']['catalytic_selection_authorized_after_this_audit_alone'] is False

def test_sg45_development_contract_is_reversal_and_birth_reset_focused():
    Parameters().validate(); assert _opposite('exposure-causal')=='defense-causal'; assert _opposite('defense-causal')=='exposure-causal'
    text=Path('src/se/experiments/subject_vm_attribution_learning_inheritance_sg45.py').read_text()
    assert 'inherit_births' in text and 'child_edge_learned_zero' in text and 'child_thought_event_count_after_birth' in text

def test_sg45_local_operator_keeps_full_frozen_panel():
    text=Path('studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/run_development_fresh_processes.py').read_text()
    assert 'SEEDS=(45001,45002)' in text
    assert 'WORLDS=("exposure-causal","defense-causal")' in text
    assert 'ARMS=("intact","child-write-cut")' in text
    assert 'stderr=log' in text
