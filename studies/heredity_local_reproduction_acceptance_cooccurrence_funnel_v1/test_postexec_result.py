from __future__ import annotations
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; RAW=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1')
spec=importlib.util.spec_from_file_location('c',HERE/'contract.py'); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
SUMMARY=HERE/'result_summary.json'
EXEC_SHA='9ec37a43dff5a343d34ff82354add0bd5391d469f5bb437e5d2c4b232da802aa'
ASSESS_CAN='dc960b7b72e288d0dc6c3dd3e8afe8237534fb875b4b5de2fd5ac234b06bc0ec'
ASSESS_FILE='3ecf051f8e783db26a26ef76b7c0f0742fe8f659b03abd154bf1bcb3808235f1'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def summary():
 d=json.loads(SUMMARY.read_text()); expected=d.pop('summary_sha256'); assert C.canonical_sha256(d)==expected; d['summary_sha256']=expected; return d

def test_frozen_target_external_raw_and_single_use_identity():
 info=C.verify_target(HERE/'target.json',ROOT); s=summary(); assert s['target_canonical_sha256']==info['target_sha256']
 assert sha(RAW/'execution.json')==EXEC_SHA and sha(RAW/'assessment.json')==ASSESS_FILE
 a=json.loads((RAW/'assessment.json').read_text()); assert a['assessment_sha256']==ASSESS_CAN
 assert len(list(RAW.glob('seed_*/seed_result.json')))==32 and not list(RAW.glob('_partial_seed_*'))
 assert s['formal_execution_invocations']==1 and s['automatic_resume_rerun_overwrite'] is False

def test_result_localizes_cross_lineage_loss_to_capacity_acceptance():
 s=summary(); assert s['classification']=='CROSS_LINEAGE_BOTH_VALID_CAPACITY_CANDIDATE_PRESENT_NO_BOTH_ACCEPTED_AFTER_CAPACITY'
 x=s['cross_lineage_pair_stage_counts_descriptive']; assert x=={'LOCAL_CONTACT':81783,'BOTH_REPRODUCTION_ELIGIBLE':55619,'BOTH_FINAL_REPRODUCE_INTENT':1319,'BOTH_VALID_CAPACITY_CANDIDATE':1319,'BOTH_ACCEPTED_AFTER_CAPACITY':0,'CANONICAL_RECIPROCAL_PAIR':0}
 assert s['cross_lineage_final_intent_acceptance_pattern_counts_descriptive']=={'neither':1314,'one':5,'both':0}
 assert s['capacity_binding_tick_count']==28675 and s['capacity_rejected_candidate_count']==233573 and s['accepted_birth_request_count']==1725
 assert s['adequacy_threshold'] is None and s['adequacy_claim'] is False and s['automatic_mechanism_change'] is False
 assert s['selection_qualification'] is False and s['V7_authorized'] is False

def test_lost_cross_pairs_have_strong_direct_heritable_contrast_and_no_auto_repair():
 s=summary(); body=s['cross_lineage_final_intent_body_differing_locus_distribution']; svm=s['cross_lineage_final_intent_subject_vm_structural_differing_element_distribution']
 assert body['count']==1319 and body['min']==body['median']==body['max']==136
 assert svm['count']==1319 and svm['min']==88 and svm['median']==184.0 and svm['max']==242
 assert s['next_p0']=='REVIEW_FRESH_LOCAL_REPRODUCTION_ACCEPTANCE_COOCCURRENCE_FUNNEL_RESULT'
