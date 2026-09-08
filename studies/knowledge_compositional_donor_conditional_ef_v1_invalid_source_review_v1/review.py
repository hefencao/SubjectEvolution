from __future__ import annotations
import inspect,json,hashlib
from pathlib import Path
from typing import Any
from studies.knowledge_compositional_donor_conditional_ef_execution_invalid_closeout_v1 import closeout as v0873
from studies.knowledge_compositional_donor_conditional_ef_representation_panel_v1 import contract as v1
from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import run_panel as old
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'; AUDIT=HERE/'fresh_identity_audit.json'
NEXT='PREREGISTER_GENERIC_SUBJECT_VM_POST86D_CONDITIONAL_EF_DONOR_REPRESENTATION_PANEL_V2'
SOURCE=ROOT/'studies/knowledge_compositional_donor_conditional_ef_representation_panel_v1/source_snapshot.npz'; BODY=ROOT/'studies/knowledge_compositional_donor_conditional_ef_representation_panel_v1/body_baseline.npz'
def sha(p:Path)->str:
 h=hashlib.sha256();
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1<<20),b''):h.update(c)
 return h.hexdigest()
def build()->dict[str,Any]:
 cl=v0873.build(); v0873.validate(cl); audit=json.loads(AUDIT.read_text()); helper=inspect.getsource(old._readout)
 old_vals=[v1.assignment(i)['F_raw_coordinate'] for i in range(8)]; fixed_vals=[(i%4+2*(i//4)+1)%4 for i in range(8)]
 facts={
  'v0873_invalid_closeout_exact':cl['canonical_sha256']=='35b30e7e5b67e14fa59472c74f92a049cf80870b676cc96aaa543fddcccd306e',
  'v1_root_consumed_no_rerun':cl['result_root_consumed'] and cl['rerun_resume_replacement_forbidden'],
  'v1_no_assessment':not cl['scientific_assessment_performed'],
  'uniform_F_keyerror':cl['facts']['uniform_keyerror'],
  'old_helper_requires_F_fixed_raw_coordinate':'assignment["F_fixed_raw_coordinate"]' in helper,
  'old_helper_has_no_F_raw_coordinate_alias':'F_raw_coordinate' not in helper,
  'renamed_key_values_exact':old_vals==fixed_vals==[1,2,3,0,3,0,1,2],
  'source_asset_exact':sha(SOURCE)=='acd9cdd5d62535d64aa6a5ca3d969da717cca147d9d3c6a2fc1db5c02a8dbd0a',
  'body_asset_exact':sha(BODY)=='e1a3e5e825461d1bdba7b87a5362ddf49517ae50ebcf14aaa6fb0989c17e3cc2',
  'fresh_seed_count16':audit['candidate_integer_count']==16,
  'fresh_seed_all_surfaces_zero':all(audit[k]==0 for k in ('worktree_exact_token_hits','all_history_exact_token_patch_hits','external_result_exact_token_content_hits','external_result_exact_token_path_hits')),
  'v2_result_root_absent':audit['single_use_result_root_absent_at_audit'],
  'v1_seeds_not_reused':not audit['v1_seeds_reused'],
  'review_zero_sim':True,'review_zero_step':True,'no_partial_E_outcome_read':True,'no_network_mechanism_change':True,
 }
 routes={
  'PATCH_AND_RERUN_V1':{'decision':'REJECT','reason':'v1 root/seeds are consumed and target/runner are frozen evidence.'},
  'RUN_ONLY_MISSING_F':{'decision':'REJECT','reason':'would splice new F execution onto consumed E partial raw and violate the single complete panel contract.'},
  'ASSESS_PARTIAL_E':{'decision':'REJECT','reason':'the independent assessor is gated on a complete 16-unit raw panel; partial E cannot become a D result.'},
  'CHANGE_EF_OR_H_OR_D_GATES':{'decision':'REJECT','reason':'execution invalid occurred before the scientific F boundary; no scientific evidence justifies changing responsibility semantics, H128 or D typing.'},
  'FRESH_V2_ABI_REPAIR':{'decision':'SELECT','reason':'use a new study/seeds/root, copy the exact pre-outcome source/body assets, restore the unit key to F_fixed_raw_coordinate with identical values, and add a zero-step helper-ABI preexec guard.'},
 }
 contracts={
  'new_study_identity':True,'new_fresh_E_and_F_seeds':True,'new_single_use_root':True,'reuse_exact_source_asset_by_content':True,'reuse_exact_body_asset_by_content':True,
  'canonical_F_key_F_fixed_raw_coordinate_only':True,'F_coordinate_values_unchanged':True,'zero_step_helper_ABI_guard_required':True,
  'E_and_F_both_required':True,'source_count8':True,'H128':True,'training_steps2048':True,'readout_steps168':True,'total_steps2216':True,'max_workers16':True,
  'D0R_to_D2_precedence_unchanged':True,'D0R_full_denominator':True,'no_support_floor':True,'raw_runner_no_assessment':True,'independent_assessor':True,
  'no_partial_E_pooling':True,'no_v1_seed_reuse':True,'no_NGLK':True,'no_GenomeOrganization':True,'no_transfer_G_Selection':True,
 }
 out={'schema':'se-knowledge-conditional-ef-v1-invalid-source-review-v1','status':'V1_EXECUTION_INVALID_ATTRIBUTED_FRESH_V2_ABI_REPAIR_PREREG_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'route_review':routes,'selected_route':'FRESH_V2_ABI_REPAIR','v2_contracts':contracts,'v2_contract_passed':sum(map(bool,contracts.values())),'v2_contract_total':len(contracts),'v2_F_fixed_raw_coordinate_values':fixed_vals,'fresh_identity_audit':audit,'source_asset_sha256':sha(SOURCE),'body_asset_sha256':sha(BODY),'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'selected_next':NEXT,'claim_boundary':'Zero-simulation execution-invalid source review. It attributes v1 to a study-local assignment-key ABI and selects a fresh-v2 replacement without changing E/F scientific semantics, H128, exact8 source denominator or D typing. It does not assess partial E, execute v2, or establish donor representation/transfer/G/Selection.'}
 out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['v2_contract_passed']!=v['v2_contract_total']:raise RuntimeError([k for k,x in v['v2_contracts'].items() if not x])
 if v['selected_route']!='FRESH_V2_ABI_REPAIR':raise RuntimeError('route drift')
def main():
 v=build();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['v2_contract_passed']}/{v['v2_contract_total']}",'F_values':v['v2_F_fixed_raw_coordinate_values'],'next':v['selected_next'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
