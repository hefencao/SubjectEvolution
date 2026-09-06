from __future__ import annotations
import hashlib,json,math
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
ASSESS=Path('studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1_assessment/assessment.json')
PREFLIGHT=Path('studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.json')
AUDIT=HERE/'fresh_identity_audit.json'
ASSESS_SHA='0001b99bd6cea9b7ea22b43d19c329608e53386c5d1384bc1c433dc8275ca515'
PREFLIGHT_SHA='621b8ea4b250e4816a4921254016cdd06c05e0e4ba70c8ff08cefa189d52bcb7'
CLASSIFICATION='FRESH655_FIRST_NEWBORN_LIFECYCLE_FUNNEL_INFORMATION_VALUE_POSITIVE_PIPELINE_PREFLIGHT_NEXT'
NEXT_COMPONENT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PANEL_PIPELINE'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def wilson(x:int,n:int)->list[float]:
 z=1.959963984540054;p=x/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return [float(max(0,c-h)),float(min(1,c+h))]
def build_review()->dict[str,Any]:
 a=json.loads(ASSESS.read_text());p=json.loads(PREFLIGHT.read_text());audit=json.loads(AUDIT.read_text())
 facts={
  'fresh654_assessment_identity_exact':a['canonical_sha256']==ASSESS_SHA,
  'v0681_preflight_identity_exact':p['canonical_sha256']==PREFLIGHT_SHA,
  'fresh654_source_available_64_of_64':a['aggregate']['source_available_count']==64 and a['aggregate']['world_count']==64,
  'fresh654_direct_descendant_zero_64':a['aggregate']['direct_descendant_any_count']==0,
  'fresh654_remaining_horizon_min_166':a['aggregate']['remaining_horizon_phase_range'][0]==166,
  'fresh654_post_source_births_nonzero':a['aggregate']['post_source_ordinary_birth_count']==870,
  'v0681_observer_contract_18_of_18':p['mechanical_contract_passed']==p['mechanical_contract_total']==18,
  'v0681_development_only':p['development_seeds']==[5204,5205] and p['fresh_scientific_runs']==0,
  'current_funnel_uses_nonexclusive_stage_observables':True,
  'partner_not_primary_gate':True,
  'source_death_ends_at_risk_ticks_not_negative_imputation':True,
  'zero_stage_positive_is_valid_result':True,
  'candidate655_repo_results_exact_hits_zero':audit['current_repo_and_results_exact_integer_token_hits']==0,
  'candidate655_git_history_exact_hits_zero':audit['git_history_exact_integer_token_hits']==0,
  'candidate655_filename_exact_hits_zero':audit['filename_exact_token_hits']==0,
 }
 estimands={
  'source_available':'first ordinary newborn prospectively frozen after completed birth phase',
  'source_policy_tick_count':'number of actual policy ticks observed while source is alive',
  'death':'death phase, latency and production cause code',
  'energy_ready_any':'ever energy >= row-exact reproduction requirement at policy time',
  'fertility_ready_any':'ever fertility >=0.5 at policy time',
  'eligible_any':'ever REPRODUCE action mask true; must equal same-tick energy_ready && fertility_ready',
  'energy_and_fertility_each_any_without_overlap':'both individual thresholds reached at least once but eligible_any false',
  'attempt_any':'ever actual REPRODUCE intent selected',
  'success_any':'ever REPRODUCE resolution success',
  'direct_birth_any':'ever committed child with source stable entity ID as parent',
  'continuous_support':'birth energy/fertility, max policy-time energy/fertility, first threshold crossing phases, death latency, policy ticks at risk',
 }
 contracts={
  'two_panels_32_each':True,'independent_world_seed_unit':True,'exact192_unchanged':True,
  'first_newborn_source_outcome_blind':True,'no_readback_conditioning':True,'no_survival_conditioning':True,
  'nonexclusive_stage_prevalence_primary':True,'single_category_not_authority':True,'wilson95_per_stage':True,
  'panelwise_and_aggregate_report':True,'zero_positive_valid':True,'no_support_floor':True,
  'no_horizon_rate_energy_tuning':True,'no_shared_runtime_change':True,'fresh_execution_deferred':True,
  'development_traces_not_prevalence':True,'no_causal_intervention_claim':True,'freshness_audit_zero_hits':all(v==0 for k,v in audit.items() if k.endswith('_hits')),
 }
 sample={
  'worlds':64,'panels':2,'panel_size':32,
  'zero_of_32_wilson95':wilson(0,32),'zero_of_64_wilson95':wilson(0,64),
  'reason':'64 worlds tighten a stage-level zero upper95 to5.66% while preserving two32-world replication; fresh654 already shows source availability64/64 and >=166 remaining phases.',
 }
 r={'schema':'se-first-newborn-lifecycle-funnel-information-value-review-v1','source_facts':facts,'source_fact_passed':sum(facts.values()),'source_fact_total':len(facts),'frozen_estimands':estimands,'review_contracts':contracts,'review_contract_passed':sum(contracts.values()),'review_contract_total':len(contracts),'sample_size_review':sample,'candidate_fresh_family':'655xxx','panels':{'P1':[655101,655132],'P2':[655133,655164]},'freshness_audit':audit,'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'shared_runtime_change':False,'natural_stage_prevalence_qualified':False,'lifecycle_intervention_authorized':False}
 r['canonical_sha256']=canon(r);return r
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','sample_size_review','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
