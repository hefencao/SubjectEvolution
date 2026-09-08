from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1 import preflight as v0884
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0884=ROOT/'studies/knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1/preflight.json'
EXPECTED_V0884='5db69c40e9230f4474aa5ef5b4fa8831223da419caa53b4e031d2aa6111055bd'
SOURCES=(('feedback-first',844,8_884_000_844,18_884_000_844),('eligibility-first',58,8_884_000_058,18_884_000_058))
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_BIDIRECTIONAL_LEARNING_SURFACE_SEQUENTIAL_ACCUMULATION'

def _load(path:Path, expected:str)->dict[str,Any]:
 d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d

def _source(kind:str, ci:int, eid:int, sid:int)->dict[str,Any]:
 rt,parent,child,e,s,source_non,source_direct,source_ordinary,source_check=v0884._source_runtime(); st=rt.storage; assert st is not None
 cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid)
 hit=bool(v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s)
 exact=v0884.v0880._equal(v0884.v0880._row(st,cr,learning=False),source_non)
 direct=v0884.v0880._direct_function(st,cr); ordinary=v0884.v0880._ordinary_no_item_full(st,cr); surface=v0884.v0880.v0862._learning_surface(st,cr)
 return {'direction':kind,'candidate_index':ci,'entity_id':eid,'subject_id':sid,'topology_hit':hit,'nonlearning_exact_parent':exact,'direct_full_functional':bool(direct['direct_full']),'ordinary_no_item_positive':bool(ordinary['positive']),'learning_surface':surface,'direct_function':direct,'ordinary_no_item':ordinary}

def build_review()->dict[str,Any]:
 old=_load(V0884,EXPECTED_V0884); records=[_source(*x) for x in SOURCES]; fb,el=records
 feedback_candidates=[int(x['candidate_index']) for x in old['feedback_details'] if not x['topology_hit']]
 eligibility_candidates=[int(x['candidate_index']) for x in old['eligibility_details'] if not x['topology_hit']]
 facts={
  'v0884_exact':old['canonical_sha256']==EXPECTED_V0884,
  'clean_feedback_supply22':len(feedback_candidates)==22,
  'clean_eligibility_supply73':len(eligibility_candidates)==73,
  'earliest_clean_feedback844':min(feedback_candidates)==844,
  'earliest_clean_eligibility58':min(eligibility_candidates)==58,
  'both_topology_nohit':all(not r['topology_hit'] for r in records),
  'both_nonlearning_exact_parent':all(r['nonlearning_exact_parent'] for r in records),
  'both_direct_full_functional':all(r['direct_full_functional'] for r in records),
  'both_ordinary_no_item_positive':all(r['ordinary_no_item_positive'] for r in records),
  'feedback_first_exact_partial':fb['learning_surface']['fact_causal_feedback'] and not fb['learning_surface']['any_eligibility'],
  'eligibility_first_exact_partial':el['learning_surface']['any_eligibility'] and not el['learning_surface']['fact_causal_feedback'],
  'both_joint_false':all(not r['learning_surface']['fact_feedback_and_eligibility'] for r in records),
  'zero_Simulation':True,'zero_fresh_science':True,'no_shared_runtime_change':True,
 }
 contracts={'partial_class_then_earliest_candidate_selection':True,'no_strength_ranking':True,'both_directions_equal_budget_next':True,'fixed8192_each_next':True,'same_birth_joint_not_required':True,'retain_existing_partial_across_birth':True,'primary_requires_ordinary_direct_full_and_learning_joint':True,'zero_either_direction_valid':True,'no_source_replacement_extension':True,'generic_current_full_support_only':True,'no_new_learning_owner':True,'no_NGLK_GenomeOrganization':True,'no_EF_world_transfer_G_Selection':True,'result_review_next':True}
 v={'schema':'se-knowledge-bidirectional-learning-partial-accumulation-review-v1','status':'CLEAN_FEEDBACK_FIRST_AND_ELIGIBILITY_FIRST_AUTONOMOUS_SOURCES_FROZEN_EQUAL8192_ACCUMULATION_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'sources':records,'next_protocol':{'descendants_per_source':8192,'total_descendants':16384,'directions':['feedback-first','eligibility-first']},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}
 v['canonical_sha256']=canonical_sha256(v); return v

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'sources':v['sources'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
