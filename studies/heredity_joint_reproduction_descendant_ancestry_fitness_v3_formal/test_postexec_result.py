from __future__ import annotations
import hashlib, json, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v3')
PREREG='180407471c2365d253afa797068817740a93f739'

def canonical(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def test_assessment_is_complete_supported_but_positive_effect_not_qualified():
    a=json.loads((RAW/'assessment.json').read_text()); expected=a.pop('assessment_sha256')
    assert canonical(a)==expected=='2c471902cb927267cf3202f581ab2bac7ce7828993f28f7e53016253623da0c0'
    assert hashlib.sha256((RAW/'assessment.json').read_bytes()).hexdigest()=='c47d55cbe3da69607f44b6904dca44d0a283dd8e83a83dede842adebba0b21fc'
    assert a['panel_complete'] is True and a['source_count']==32 and a['world_steps_observed']==68157 and a['world_step_budget_respected'] is True
    assert a['effective_exposure_source_count']==26
    d=a['direction_assessment']; assert d['direction_evaluated'] is True
    assert d['status']=='COMMON_EXPOSURE_SUPPORTED_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED'
    assert d['positive_primary_delta_source_count']==7 and d['required_positive_primary_delta_source_count']==20 and d['primary_delta_median']==0.0
    assert a['selection_qualification'] is a['V7_authorized'] is False

def test_execution_and_manifest_are_single_use_complete_and_checksum_bound():
    e=json.loads((RAW/'execution.json').read_text())
    assert hashlib.sha256((RAW/'execution.json').read_bytes()).hexdigest()=='a6da699549abb91423ac9b5429a5c2ce84efa1ab3aebd737f50325314479eb98'
    assert e['target_sha256']=='8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a'
    assert e['requested_max_workers']==e['resolved_max_workers']==16 and e['completed_source_count']==e['expected_source_count']==32 and e['partial_source_count']==0
    assert e['scientific_assessment_performed'] is e['automatic_resume_rerun_overwrite'] is False
    m=json.loads((RAW/'artifact_manifest.json').read_text()); expected=m.pop('manifest_sha256')
    assert canonical(m)==expected=='56bf5de17f98c817d97d251652e5474a382052b3d6e74c6ccab263558a274457'
    assert hashlib.sha256((RAW/'artifact_manifest.json').read_bytes()).hexdigest()=='3a1157bb64df6dd1e658d4b10d20c36070fb748ce8666d1df0282689120bf51e'
    assert len([x for x in m['artifacts'] if 'seed' in x])==32

def test_tracked_summary_is_checksum_bound_and_preserves_claim_boundary():
    s=json.loads((HERE/'result_summary.json').read_text()); expected=s.pop('summary_sha256'); assert canonical(s)==expected
    assert s['effective_exposure_source_count']==26 and s['support_floor']==8
    assert s['positive_primary_delta_source_count']==7 and s['required_positive_primary_delta_source_count']==20 and s['primary_delta_median']==0.0
    d=s['descriptive_decomposition']; assert d['positive_primary_delta_source_count']==7 and d['negative_primary_delta_source_count']==9 and d['zero_primary_delta_source_count']==10
    assert d['positive_mediation_delta_source_count']==7 and d['negative_mediation_delta_source_count']==10 and d['zero_mediation_delta_source_count']==9
    assert d['primary_delta_at_post_landmark_steps']['256']['positive']==4 and d['primary_delta_at_post_landmark_steps']['512']['positive']==6 and d['primary_delta_at_post_landmark_steps']['1024']['positive']==7
    assert d['landmark_joint_successful_reproduce_participant_sum']==54 and d['landmark_independent_successful_reproduce_participant_sum']==36
    assert d['landmark_joint_birth_count_sum']==28 and d['landmark_independent_birth_count_sum']==36
    i=s['interpretation']; assert i['effective_exposure_support_adequate'] and i['joint_transaction_expression_observed']
    assert i['positive_descendant_ancestry_effect_qualified'] is i['negative_effect_claim_authorized'] is i['selection_qualification'] is i['V7_authorized'] is False

def test_frozen_source_identity_is_recoverable_from_preregistration_commit():
    target=json.loads((HERE/'target.json').read_text()); assert target['canonical_sha256']=='8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a'
    for item in target['source_identity']:
        content=subprocess.check_output(['git','show',f"{PREREG}:{item['path']}"],cwd=ROOT)
        assert hashlib.sha256(content).hexdigest()==item['sha256'],item['path']
