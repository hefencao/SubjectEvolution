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


def test_sg45_frozen_development_v2_preserves_birth_ownership_and_mixed_relearning_strength():
    import json
    from pathlib import Path
    report=json.loads(Path('studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/development_v2/development_report.json').read_text(encoding='utf-8'))
    assert report['source_count'] == 2
    assert report['qualified_development_sources'] == 1
    combos=[c for s in report['sources'] for c in s['combinations']]
    assert len(combos) == 8
    for c in combos:
        g=c['gates']
        assert g['parent_learned_before_birth']
        assert g['structure_exact_inherited']
        assert g['learned_content_reset']
        assert g['dynamic_eligibility_reset']
        assert g['thought_history_reset']
        assert g['child_physical_ground_truth']
        assert g['child_relearns_causal_behavior']
        assert g['write_cut_retained_edge_zero']
        assert g['write_cut_behavior_zero']
    assert sum(c['gates']['child_relearns_causal_edge'] for c in combos) == 7


def test_sg45_formal_gate_reuses_sg44_causal_floors_without_lamarckian_copy():
    from se.experiments.subject_vm_attribution_learning_inheritance_formal_sg45 import FormalCriteria
    c=FormalCriteria(); c.validate()
    assert c.child_causal_edge_floor == 0.25
    assert c.child_causal_behavior_floor == 0.20
    assert c.required_source_count == 7


def test_sg45_frozen_formal_target_verifies():
    from pathlib import Path
    from se.experiments.subject_vm_attribution_learning_inheritance_formal_sg45 import verify_target
    r=verify_target(target_path=Path('protocols/targets/subject_vm_attribution_learning_inheritance_sg45_v1.json'),project_root=Path('.'))
    assert r['passed'] is True
    assert r['formal_seed_count'] == 8
    assert r['expected_record_count'] == 64
