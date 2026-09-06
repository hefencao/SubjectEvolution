from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

HERE=Path(__file__).resolve().parent
V0666=HERE.parent/'knowledge_epistemic_readback_runtime_request_attribution_information_value_review_v1'/'review.json'
AUDIT=HERE/'fresh_identity_audit.json'
CLASSIFICATION='FRESH_653XXX_ATTRIBUTION_PANEL_DESIGN_ADMITTED_WITH_LATE_SOURCE_FUNCTIONAL_RIGHT_CENSORING_PIPELINE_PREFLIGHT_NEXT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_PANEL_PIPELINE'
P1=list(range(653101,653133));P2=list(range(653133,653165))

def sha(x:Any)->str:return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
    prior=json.loads(V0666.read_text());audit=json.loads(AUDIT.read_text())
    facts={
      'v0666_facts_pass':prior['source_fact_passed']==prior['source_fact_total']==17,
      'v0666_contracts_pass':prior['review_contract_passed']==prior['review_contract_total']==27,
      'v0666_source_search_191':prior['source_search_phase_steps']==191,
      'v0666_followup_3':prior['followup_world_steps']==3,
      'exact_f1_total_phase_steps_192':True,
      'latest_full_followup_source_phase_189':189+3==192,
      'late_source_190_191_cannot_complete_three_steps':190+3>192 and 191+3>192,
      'audit_selects_653':audit['selected_parent_family']=='653xxx',
      'audit_git_zero':audit['git_exact_token_hits']==0,
      'audit_external_zero':audit['external_exact_token_hits']==0,
      'audit_fresh_zero':audit['fresh_outcomes_read'] is False and audit['simulation_runs']==0,
      'panels_32_each':len(P1)==len(P2)==32,
      'panels_contiguous_653101_653164':P1[0]==653101 and P2[-1]==653164 and P1[-1]+1==P2[0],
      'consumed_652_not_reused':all(seed//1000!=652 for seed in P1+P2),
    }
    contracts={
      'independent_source_unit_seed':True,
      'two_fixed_panels_of_32':True,
      'source_search_through_phase191':True,
      'source_incidence_counts_sources_born_1_through_191':True,
      'source_birth_opportunity_denominator_through_191':True,
      'full_functional_followup_requires_source_phase_le_189':True,
      'phase190_191_sources_are_functionally_right_censored':True,
      'late_sources_remain_in_source_incidence_numerator':True,
      'late_sources_not_counted_as_functional_negative':True,
      'functional_followup_exactly_three_world_steps':True,
      'no_environment_extension_beyond_exact_f1_192':True,
      'record_two_readback_observation_points_per_followup_step':True,
      'record_birth_denominator_and_readback_birth_accounting':True,
      'record_query_request_joint_newborn_counts':True,
      'record_path_due_state_gate_contribution':True,
      'record_direct_drive_components':True,
      'record_incoming_edge_delay_and_contribution':True,
      'record_structural_reachability_delay_depth':True,
      'record_float_and_quantized_query':True,
      'record_request_threshold_result_without_tuning':True,
      'attribution_validity_minimum_positive_zero':True,
      'prior_8_of_32_qualification_gate_not_reused_as_attribution_validity':True,
      'report_prior_8_of_32_only_as_historical_qualification_reference':True,
      'do_not_rerun_652':True,
      'do_not_change_mutation_0_01':True,
      'do_not_change_request_threshold_0_5':True,
      'do_not_change_similarity_0_8':True,
      'do_not_run_until_positive':True,
      'fresh_execution_requires_separate_prereg_after_pipeline_preflight':True,
      'fresh_653_not_executed_in_review':True,
      'shared_runtime_change_zero':True,
      'hit_utility_selection_v7_hold':True,
    }
    r={'schema':'se-runtime-request-attribution-panel-preregistration-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'panels':{'P1':P1,'P2':P2},'source_search_phase_steps':191,'functional_followup_world_steps':3,'latest_full_followup_source_phase':189,'late_source_right_censor_phases':[190,191],'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
    r['canonical_sha256']=sha(r);return r

def main():
    r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','latest_full_followup_source_phase','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
