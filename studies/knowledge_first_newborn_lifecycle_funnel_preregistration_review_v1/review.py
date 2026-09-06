from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
INFO=Path('studies/knowledge_first_newborn_lifecycle_funnel_information_value_review_v1/review.json')
PIPE=Path('studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/development_runner_preflight.json')
AUDIT=Path('studies/knowledge_first_newborn_lifecycle_funnel_information_value_review_v1/fresh_identity_audit.json')
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_lifecycle_funnel_panel_v1')
INFO_SHA='96d153a1b3065c9ab6f879af8ea4b9d3e1690ae8262beefb40b7eb28c8b8d87a'
PIPE_SHA='3342d852be962e1d4558b8fffd8b2c1b72c5c647543fd5ba9a8115bca0f27281'
CLASSIFICATION='FRESH655_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PREREGISTRATION_DESIGN_ADMITTED_TARGET_FREEZE_NEXT'
NEXT_COMPONENT='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PANEL'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 i=json.loads(INFO.read_text());p=json.loads(PIPE.read_text());a=json.loads(AUDIT.read_text())
 facts={
  'information_value_review_exact':i['canonical_sha256']==INFO_SHA,
  'actual_runner_preflight_exact':p['canonical_sha256']==PIPE_SHA,
  'actual_runner_contracts_complete':p['mechanical_contract_passed']==p['mechanical_contract_total']==16,
  'candidate_family_655_exact':i['candidate_fresh_family']=='655xxx',
  'freshness_current_hits_zero':a['current_repo_and_results_exact_integer_token_hits']==0,
  'freshness_history_hits_zero':a['git_history_exact_integer_token_hits']==0,
  'freshness_filename_hits_zero':a['filename_exact_token_hits']==0,
  'single_use_result_root_absent':not RESULT_ROOT.exists(),
 }
 target={
  'panels':{'P1':[655101,655132],'P2':[655133,655164]},
  'independent_source_count':64,'panel_size':32,'phase_horizon':192,'arm':'intact-lifetime-plasticity',
  'source':'prospective first ordinary newborn after completed birth phase; within-phase tie lowest stable entity_id',
  'formal_authority':'nonexclusive source-level lifecycle stages plus first-crossing/max continuous support',
  'stage_fields':['energy_ready_any','fertility_ready_any','eligible_any','energy_and_fertility_each_any_without_overlap','attempt_any','success_any','direct_birth_any'],
  'support_fields':['source_policy_tick_count','death_phase','death_latency','death_cause','birth_energy','birth_fertility','max_energy_at_policy','max_fertility_at_policy_feature','first_energy_ready_phase','first_fertility_ready_phase','first_eligible_phase','first_attempt_phase','first_success_phase'],
  'category_secondary_only':True,'source_absence_separate':True,'zero_positive_valid':True,'support_floor':None,
 }
 execution={'single_cli_invocation':True,'max_workers':16,'single_use_result_root':str(RESULT_ROOT),'partial_to_final_atomic_per_seed':True,'automatic_resume_rerun_overwrite':False,'no_seed_replacement':True,'no_horizon_extension':True,'no_rate_energy_tuning':True,'fresh_execution_before_prereg_commit':False}
 assessment={'raw_execution_interpretation':False,'separate_assessor_required':True,'wilson95_per_stage':True,'panelwise_and_aggregate':True,'no_causal_intervention_from_descriptive_stage':True,'readback_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
 contracts={
  'target_freezes_two_by_32':True,'target_freezes_exact192':True,'target_freezes_first_newborn_outcome_blind':True,
  'target_freezes_nonexclusive_stage_authority':True,'category_not_primary':True,'zero_positive_valid':True,'no_support_floor':True,
  'source_absence_separate':True,'actual_runner_preflight_pinned':True,'max_workers16':True,'single_use_root_absent':not RESULT_ROOT.exists(),
  'no_resume_rerun_overwrite':True,'no_seed_replacement':True,'no_horizon_rate_energy_tuning':True,
  'raw_assessment_separate':True,'no_lifecycle_intervention_authorized':True,'no_readback_qualification':True,'fresh_execution_deferred_until_canonical_prereg':True,
 }
 r={'schema':'se-first-newborn-lifecycle-funnel-preregistration-review-v1','source_facts':facts,'source_fact_passed':sum(facts.values()),'source_fact_total':len(facts),'frozen_target_design':target,'execution_contract':execution,'assessment_boundary':assessment,'review_contracts':contracts,'review_contract_passed':sum(contracts.values()),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
