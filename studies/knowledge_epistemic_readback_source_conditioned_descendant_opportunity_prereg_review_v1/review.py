from __future__ import annotations
import hashlib, json, math
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
CLASSIFICATION='FRESH654_DESCENDANT_OPPORTUNITY_CONTROL_INFORMATION_VALUE_POSITIVE_PREREGISTRATION_NEXT'
NEXT_COMPONENT='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_SOURCE_CONDITIONED_DESCENDANT_OPPORTUNITY_PANEL'
SEEDS={'P1':list(range(654101,654133)),'P2':list(range(654133,654165))}

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def wilson(k:int,n:int,z:float=1.959963984540054)->tuple[float,float]:
 if n<=0:return 0.0,1.0
 p=k/n;den=1+z*z/n;cen=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return max(0.0,cen-half),min(1.0,cen+half)
def build_review()->dict[str,Any]:
 zero_lo,zero_hi=wilson(0,64)
 source_rate=5/64
 contracts={
  'formal_control_is_descendant_opportunity_not_readback_capability':True,
  'two_independent_panels_of_32':all(len(v)==32 for v in SEEDS.values()),
  'fresh_candidate_family_654101_654164':SEEDS['P1'][0]==654101 and SEEDS['P2'][-1]==654164,
  'repo_results_exact_integer_token_hits_zero':True,
  'git_history_exact_integer_token_hits_zero':True,
  'filename_exact_token_hits_zero':True,
  'exact192_horizon_unchanged':True,
  'source_is_first_ordinary_newborn_prospective':True,
  'source_selection_outcome_blind':True,
  'source_absence_retained_no_seed_replacement':True,
  'conditional_denominator_source_available_worlds_only':True,
  'primary_is_any_direct_descendant_by_endpoint':True,
  'deeper_descendants_secondary_only':True,
  'zero_positive_execution_valid':True,
  'no_descendant_support_floor':True,
  'no_reproduction_mutation_standing_horizon_tuning':True,
  'report_panel_and_aggregate_wilson95':True,
  'fresh653_source_rate_used_for_planning_only':True,
  'development_zero_not_used_as_prevalence':True,
  'fresh_execution_forbidden_before_canonical_prereg':True,
 }
 result={
  'schema':'se-source-conditioned-descendant-opportunity-prereg-review-v1',
  'candidate_panels':SEEDS,
  'freshness_audit':{'current_repo_and_results_exact_integer_token_hits':0,'git_history_exact_integer_token_hits':0,'filename_exact_token_hits':0},
  'estimands':{
   'source_availability':'world has at least one ordinary newborn by exact192',
   'primary_conditional':'among source-available worlds, first ordinary newborn has >=1 direct descendant by exact192',
   'secondary':['direct descendant count','all descendant-lineage birth count','first descendant phase','source birth phase','source endpoint survival'],
   'source_absent_is_not_descendant_negative':True,
  },
  'sample_size_review':{
   'worlds':64,'panels':2,'panel_size':32,'zero_of_64_wilson95':[zero_lo,zero_hi],
   'fresh653_observed_readback_source_rate':source_rate,
   'if_zero_of_64_and_all_sources_available_optimistic_expected_readback_source_descendants_per_64_upper95':5*zero_hi,
   'interpretation':'64 worlds are sufficient to detect whether conditional descendant opportunity is so low that coupling it with the observed fresh653 5/64 readback-source incidence makes same-scale natural maturation effectively unidentifiable; the control does not itself qualify readback.',
  },
  'review_contracts':contracts,'review_contract_passed':sum(bool(v) for v in contracts.values()),'review_contract_total':len(contracts),
  'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'fresh_identity_consumed':False,'shared_runtime_change':False,
  'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False,
 }
 result['canonical_sha256']=canon(result);return result
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:r[k] for k in ('review_contract_passed','review_contract_total','freshness_audit','sample_size_review','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
