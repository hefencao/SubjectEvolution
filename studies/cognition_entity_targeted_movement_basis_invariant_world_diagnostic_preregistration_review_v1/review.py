from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
V586=PROJECT/'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_pipeline_preflight_v1/preflight.json'
F422_TARGET=PROJECT/'studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/target.json'
F422_ASSESS=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/assessment.json')
V583=PROJECT/'studies/cognition_subject_vm_trace_basis_invariant_transfer_assay_preflight_v1/preflight.json'
SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-preregistration-review-v1'

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build_review()->dict[str,Any]:
 p=json.loads(V586.read_text());t=json.loads(F422_TARGET.read_text());a=json.loads(F422_ASSESS.read_text());assay=json.loads(V583.read_text())
 if t['source_count']!=32 or t['world_steps_per_source']!=1024 or t['maximum_total_world_steps']!=32768:raise RuntimeError('fresh422 budget authority drift')
 if p['config_contract']['input_width']!=462 or p['world_pipeline']['offline_sidecar_world_state_exact'] is not True:raise RuntimeError('v586 pipeline authority drift')
 if assay['causal_carrier_shape']!=[4,192]:raise RuntimeError('basis assay drift')
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_WORLD_DIAGNOSTIC_PREREGISTRATION_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,
  'budget_authority':{'source_count':32,'world_steps_per_source':1024,'maximum_total_world_steps':32768,'source':'fresh422 same breadth/currentness estimand','selected_from_v586_mechanical_rank':False,'window_extension_authorized':False,'source_replacement_authorized':False},
  'world_profile':{'input_width':462,'trace_width':24,'standing_generations':3,'standing_owner_probability':0.75,'standing_role':'outcome-free entry only','ecological_owner_probability':0.01,'topology_physical_cost_enabled':True,'arm_count':1,'bearing_expression_cut':True,'movement_effect_or_fitness_primary':False},
  'primary':{'type':'source-support breadth diagnostic','move_social_candidate':'move_social_candidate','external_reference_supply':'move_social_external_reference_any','graph_external_selection':'move_social_single_external_selection','same_record_external_selection_present':'move_social_single_external_selected_present','direct_external_bound':'move_social_direct_external_bound','rule':t['breadth_factor_rule'],'tie_rule':t['breadth_tie_rule'],'scope':t['breadth_factor_scope'],'pass_fail_threshold':None,'historical422_classification_descriptive_only':a['breadth_classification'],'historical422_not_causal_control':True},
  'currentness_secondary':{'metrics':t['currentness_metrics'],'reference_age_bucket_count':t['reference_age_bucket_count'],'cannot_redefine_primary':True},
  'basis_invariant_sidecar':{'prospective':True,'sampling':'final-alive subjects sorted by sha256(source_seed|stable_entity_id), first24; all if fewer','max_endpoints_per_source':24,'maximum_panel_endpoints':768,'snapshot':'all structural arrays plus owner identity','replay':'fresh-zero state; 4 external observed-current impulses; 8 ticks; full24 trace trajectory','carrier_shape':[4,192],'support':'rank>=1','rank_distribution_reported':True,'pass_fail_threshold':None,'cannot_redefine_primary':True,'mechanical_v586_rank_counts_ignored_for_budget':True},
  'execution_governance':{'raw_assessment_separate':True,'raw_must_not_compute_basis_rank':True,'raw_closeout_must_not_read_scientific_direction':True,'independent_assessor_single_use':True,'runner_single_use':True,'max_workers_allowed':[0,16],'preferred_max_workers':16,'run_until_positive':False,'parameter_changes':False,'contact_effect_requalification':False,'selection_qualification':False,'V7_authorized':False},
  'decision':{'fresh_preregistration_authorized_after_review_canonical':True,'fresh_family_selected_in_this_review':False,'next_p0':'PREREGISTER_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BASIS_INVARIANT_EVOLVED_TOPOLOGY_WORLD_DIAGNOSTIC'},
  'source_identity':{str(x.relative_to(PROJECT)):fsha(x) for x in (V586,F422_TARGET,V583)},
  'classification':'FIXED_32X1024_ONE_ARM_WORLD_DIAGNOSTIC_ESTIMAND_AND_BASIS_INVARIANT_SIDECAR_PREREGISTRATION_CONTRACT_QUALIFIED_FRESH_PREREGISTRATION_NEXT'
 }
 body['canonical_sha256']=csha(body);return body

def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'budget':v['budget_authority'],'classification':v['classification']}))
if __name__=='__main__':main()
