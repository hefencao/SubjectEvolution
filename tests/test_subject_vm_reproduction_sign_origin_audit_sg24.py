from pathlib import Path
from se.experiments.subject_vm_reproduction_sign_origin_audit_sg24 import audit, STATUS

def test_sg24_frozen_origin_audit_resolves_pooled_exposure_vs_sign_resolution(tmp_path:Path)->None:
    out=audit(target_path='protocols/targets/subject_vm_denovo_context_joint_value_formation_sg19_v1.json',formal_assessment_path='studies/d1z_subject_vm_denovo_context_joint_value_formation_sg19_v1/formal/sg19_formal_assessment.json',source_dir='studies/d1z_subject_vm_denovo_context_joint_value_formation_sg19_v1/formal/sources',output=tmp_path/'audit.json')
    assert out['status']==STATUS; assert out['sg19_pooled_exposure_qualified'] is True
    assert out['reproduction_second_locus_sources_with_any_origin']==5; assert out['reproduction_second_locus_sources_with_both_signs']==3
    assert out['pooled']['positive']['origin_count']==15; assert out['pooled']['negative']['origin_count']==18
    assert out['pooled']['positive']['total_final_alive_descendants']==10; assert out['pooled']['negative']['total_final_alive_descendants']==10
    assert out['qualified_capability_claim'] is False

def test_sg24_audit_is_observer_only_and_rare_invasion_is_next_boundary():
    text=Path('studies/d1z_subject_vm_reproduction_sign_origin_audit_sg24_v1/README.md').read_text(encoding='utf-8')
    assert '不重跑世界' in text; assert '稀有新 sign 入侵 neutral resident' in text; assert 'whole-graph write-cut' in text
