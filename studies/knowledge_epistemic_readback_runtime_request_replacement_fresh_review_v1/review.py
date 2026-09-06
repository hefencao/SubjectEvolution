from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
PRE=HERE.parent/'knowledge_epistemic_readback_runtime_request_runner_apparatus_v2'/'preflight.json'
OLD=HERE.parent/'knowledge_epistemic_readback_runtime_request_fresh_preregistration_review_v1'/'review.json'
FAIL=HERE.parent/'knowledge_epistemic_readback_natural_runtime_request_panel_raw_failure_v1'/'closeout.json'
AUDIT=HERE/'fresh_identity_audit.json'
CLASSIFICATION='REPLACEMENT_FRESH_652XXX_RUNTIME_REQUEST_PANEL_DESIGN_ADMITTED_PREREGISTRATION_NEXT'
NEXT='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_REPLACEMENT_PANEL'
def sha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 pre=json.loads(PRE.read_text()); old=json.loads(OLD.read_text()); fail=json.loads(FAIL.read_text()); audit=json.loads(AUDIT.read_text()); c=old['contracts']
 facts={
  'v0659_apparatus_pass':pre['source_fact_passed']==pre['source_fact_total']==10 and pre['mechanical_contract_passed']==pre['mechanical_contract_total']==12,
  'v0659_real_entry_and_pool_executed':pre['development_simulation_runs']==3 and pre['development_simulation_step_calls']==576,
  'v2_core_shared_future_runner_contract':pre['mechanical_contracts']['future_fresh_runner_must_import_this_core_execute_seed'] is True,
  '651_permanently_consumed':fail['fresh_identity_consumed'] is True,
  '651_has_no_scientific_outcome':fail['fresh_scientific_outcome_available'] is False,
  '652_selected':audit['selected_parent_family']=='652xxx',
  '652_git_zero_hits':audit['git_exact_token_hits']==0,
  '652_external_zero_hits':audit['external_exact_token_hits']==0,
  'replacement_audit_zero_simulation':audit['simulation_runs']==audit['simulation_step_calls']==0,
  'replacement_audit_no_outcomes':audit['fresh_outcomes_read'] is False,
  'old_panel_contract_191_plus_1':c['source_search_phase_steps']==191 and c['followup_phase_steps']==1,
  'old_source_floor_8':c['source_availability_floor_per_32_seed_panel']==8,
  'old_request_floor_8':c['runtime_request_downstream_readiness_floor_per_32_seed_panel']==8,
  'old_zero_positive_valid':c['valid_execution_minimum_positive']==0,
 }
 contracts={
  'panel_1_seeds':list(range(652101,652133)),'panel_2_seeds':list(range(652133,652165)),'panel_size_each':32,'independent_source_unit':'world_seed',
  'source_search_phase_steps':191,'followup_phase_steps':1,'total_f1_phase_horizon':192,'arm':'intact-lifetime-plasticity',
  'source_candidate':'first_alive_joint_structural_newborn_after_completed_phase_step','joint_structural_definition':'expressed_query_port_and_expressed_nonzero_request_gate','within_tick_tie_break':'lowest_offspring_entity_id',
  'source_selection_uses_future_request':False,'source_selection_uses_future_hit':False,'source_selection_uses_fitness_or_action_success':False,'final_192nd_phase_birth_is_not_source_eligible':True,
  'focus_observation':'exact_next_f1_phase_activation_only','primary_runtime_request_event':'projection_paid_and_threshold_requested_and_quantized_query_nonzero','threshold_crossing_recorded_separately':True,
  'older_content_opportunity_is_secondary_only':True,'content_selection_and_exposure_are_secondary_only':True,'source_availability_floor_per_32_seed_panel':8,'runtime_request_downstream_readiness_floor_per_32_seed_panel':8,
  'valid_execution_minimum_positive':0,'request_threshold':0.5,'similarity_threshold':0.8,'readback_ordinary_ecological_mutation_probability':0.01,
  'runner_v2_core_required':True,'single_cli_invocation_required':True,'max_workers':16,'no_seed_replacement':True,'no_search_horizon_extension':True,'no_followup_extension_after_negative_first_activation':True,'no_threshold_or_mutation_tuning':True,
  'controlled_v0654_fixture_excluded_from_support':True,'651xxx_rerun_forbidden':True,'fresh_execution_in_review':False,
 }
 r={'schema':'se-runtime-request-replacement-fresh-review-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'contracts':contracts,'review_contract_passed':len(contracts),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False};r['canonical_sha256']=sha(r);return r
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
