import json
from pathlib import Path

def test_sg45_frozen_formal_negative_and_birth_ownership_boundary():
    report=json.loads(Path('studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/formal/formal_report.json').read_text())
    assessment=json.loads(Path('studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/formal/formal_assessment.json').read_text())
    assert assessment['status']=='NOT-QUALIFIED-NONLAMARCKIAN-ATTRIBUTION-LEARNING-CAPACITY-INHERITANCE'
    assert assessment['qualified_source_count']==5
    combos=[c for s in report['sources'] for c in s['combinations']]
    assert len(combos)==32
    for gate in ('parent_learned_before_birth','structure_exact_inherited','learned_content_reset','dynamic_eligibility_reset','thought_history_reset','child_physical_ground_truth','child_relearns_causal_behavior','write_cut_retained_edge_zero'):
        assert sum(c['gates'][gate] for c in combos)==32
    assert sum(c['gates']['child_relearns_causal_edge'] for c in combos)==30
    assert sum(c['gates']['write_cut_behavior_zero'] for c in combos)==30

def test_sg45_diagnosis_preserves_formal_failure_without_claiming_content_leak():
    d=json.loads(Path('studies/d1z_subject_vm_attribution_learning_inheritance_sg45_v1/formal/formal_diagnosis.json').read_text())
    assert d['interpretation']['formal_gate_failure_is_real'] is True
    assert d['interpretation']['acquired_content_inheritance_detected'] is False
    assert d['write_cut_sensor_confound']['paired_action_draws_identical_pre_post'] is True
