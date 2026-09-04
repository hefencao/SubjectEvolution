from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
V572=PROJECT/'studies/cognition_subject_vm_evolved_structure_input_trace_causal_transfer_v1/target.json'
V577=PROJECT/'studies/cognition_subject_vm_standing_ecological_functional_supply_pipeline_preflight_v1/preflight.json'
SCHEMA='se-cognition-subject-vm-standing-ecological-functional-audit-estimand-review-v1'
SOURCE_COUNT=32; LINEAGES=24; STANDING_GENS=3

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def build_review()->dict[str,Any]:
 old=json.loads(V572.read_text()); pre=json.loads(V577.read_text())
 budgets=list(old['source_budgets'])
 if budgets != [53]*12+[52]*20 or sum(budgets)!=1676: raise RuntimeError('realistic ecological budget authority drift')
 if pre['classification']!='STANDING_ECOLOGICAL_SNAPSHOT_FUNCTIONAL_REPLAY_PIPELINE_MECHANICALLY_QUALIFIED_FRESH_PREREGISTRATION_REVIEW_NEXT': raise RuntimeError('pipeline preflight authority drift')
 standing_per_source=LINEAGES*STANDING_GENS; standing_total=SOURCE_COUNT*standing_per_source
 endpoints=SOURCE_COUNT*LINEAGES
 body={
  'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_PREREGISTRATION_DESIGN_REVIEW','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,
  'panel_geometry':{'source_count':SOURCE_COUNT,'lineages_per_source':LINEAGES,'production_role_free_bootstrap_per_source':True,'standing_generations':STANDING_GENS,'standing_births_per_source':standing_per_source,'standing_births_total':standing_total,'ecological_source_budgets':budgets,'ecological_births_total':sum(budgets),'total_mutation_births':standing_total+sum(budgets),'endpoint_count':endpoints,'all_endpoint_snapshots':True},
  'profile':{'standing_owner_probability':0.75,'standing_role':'outcome-free source-health/entry only','ecological_owner_probability':0.01,'ecological_role':'ordinary continuation only','address_field_probability':0.65,'presence_field_probability':0.65,'trace_probability':0.65,'input_schema':'schema-factorized-operations-v1','nglk_enabled':True,'task_specific_weighting':False},
  'raw_contract':{'single_use':True,'all_birth_opportunities_execute':True,'run_until_positive':False,'records_standing_generation_accounting':True,'records_ecological_birth_accounting':True,'persists_one_full_endpoint_npz_per_source':True,'snapshot_count':SOURCE_COUNT,'endpoint_count':endpoints,'functional_matrix_computed_in_raw':False,'scientific_direction_read_in_raw_closeout':False},
  'assessment_contract':{'single_use_independent':True,'restore_dynamic_state':'fresh zero','functional_replay_horizon_ticks':8,'causal_matrix_shape':[4,4],'input_slots':[1,2,3,4],'trace_ports':[1,2,3,4],'primary_estimand':'source support for >=1 endpoint with >=1 exact-nonzero diagonal causal influence','minimum_positive_required':0,'classification':{'0':'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_NOT_OBSERVED_IN_FULL_STANDING_ECOLOGICAL_FIXED_BUDGET','1..32':'FUNCTIONAL_INPUT_TO_TRACE_TRANSFER_OBSERVED_IN_FULL_STANDING_ECOLOGICAL_FIXED_BUDGET'},'endpoint_support_reported':True,'diagonal_and_offdiagonal_counts_reported':True,'max_effect_reported':True,'structural_supply_sidecars':{'external_current_input_endpoint_and_source_support':True,'entity_reference_trace_endpoint_and_source_support':True,'both_and_matching_coordinate_supply':True},'direct_same_node_motif_gate':False},
  'interpretation':{'fresh424_ecological_only_used_as_causal_control':False,'fresh424_may_be_background_only':True,'positive_result_does_not_identify_standing_causal_effect':True,'zero_result_does_not_authorize_pool_or_rate_widening':True,'natural_world_use_or_fitness_claim':False,'selection_qualification':False,'V7_authorized':False},
  'governance':{'fresh_family_selected_only_after_this_review_canonical':True,'prospective_identity_audit_required':True,'raw_and_assessment_separate_canonical_units':True,'no_source_replacement_after_outcome':True},
  'authority':{'ecological_budget_target_sha256':fsha(V572),'pipeline_preflight_sha256':fsha(V577),'pipeline_preflight_canonical':pre['canonical_sha256']},
  'decision':{'fresh_preregistration_authorized':True,'fresh_execution_authorized':False,'next_p0':'PREREGISTER_GENERIC_SUBJECT_VM_STANDING_ECOLOGICAL_INPUT_TO_TRACE_CAUSAL_TRANSFER_AUDIT'},
  'classification':'FULL_STANDING_ECOLOGICAL_FUNCTIONAL_AUDIT_ESTIMAND_AND_FIXED_BUDGET_QUALIFIED_FRESH_PREREGISTRATION_NEXT',
 }
 body['canonical_sha256']=csha(body);return body

def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification'],'standing_births':v['panel_geometry']['standing_births_total'],'ecological_births':v['panel_geometry']['ecological_births_total'],'endpoints':v['panel_geometry']['endpoint_count']}))
if __name__=='__main__':main()
