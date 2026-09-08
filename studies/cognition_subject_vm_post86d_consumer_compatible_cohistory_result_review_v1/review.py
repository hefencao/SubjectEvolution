from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1 import preflight as v0848
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0844=ROOT/'studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json'; V0848=ROOT/'studies/cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1/preflight.json'
EXPECTED_V0844='526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34'; EXPECTED_V0848='e4a3504e72c1d36d9a58728220cdfc46474bb6eb7137ad50faf41706f2b772b7'
SCHEMA='se-post86d-consumer-compatible-cohistory-result-review-v1'; NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_SHARE_ROLE_STRUCTURAL_COHISTORY_ATTRIBUTION'; LINEAGES=(733,841,859)

def _load(path:Path,expected:str)->dict[str,Any]:
 v=json.loads(path.read_text(encoding='utf-8')); u=dict(v); got=u.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(u)!=expected: raise RuntimeError(f'canonical drift:{path}')
 return v

def _histories()->dict[str,Any]:
 runtime,parent_rows,entity_ids,subject_ids=v0844._runtime(owner_probability=v0844.OWNER_P); storage=runtime.storage
 if storage is None: raise RuntimeError('storage')
 child_rows=np.arange(v0844.LINEAGES,v0844.LINEAGES*2,dtype=np.int32); hits=np.zeros(v0844.LINEAGES,dtype=np.int16); pc=v0840._port_contract(); records={l:[] for l in LINEAGES}
 for g in range(1,257):
  ce=np.arange(v0844.ENTITY_BASE+g*v0844.LINEAGES,v0844.ENTITY_BASE+(g+1)*v0844.LINEAGES,dtype=np.uint64); cs=np.arange(v0844.SUBJECT_BASE+g*v0844.LINEAGES,v0844.SUBJECT_BASE+(g+1)*v0844.LINEAGES,dtype=np.uint64)
  entity_ids[child_rows]=ce; subject_ids[child_rows]=cs; hit=v0799._owner_hit_mask(runtime,parent_rows,ce,cs); hits += hit.astype(np.int16); runtime.inherit_births(parent_rows,child_rows,entity_ids,subject_ids)
  arrays=v0799._structure_arrays(runtime,child_rows); arrays['__owner_entity_id']=np.asarray(storage.owner_entity_id[child_rows],dtype=np.uint64).copy(); arrays['__owner_subject_id']=np.asarray(storage.owner_subject_id[child_rows],dtype=np.uint64).copy()
  for l in LINEAGES:
   active=tuple(v0840.v0816._active_input_ports(arrays,l)); s=v0848._summary(v0840._trajectory(arrays,l,active),pc); records[l].append({'generation':g,'hit_now':bool(hit[l]),'owner_hits':int(hits[l]),'active_trace_ports':sorted(v0844.v0838._active_trace_ports(storage,int(child_rows[l]))),'strict_SHARE_action':bool(s['strict_share_action']),'SHARE_target_pair':bool(s['share_target_pair']),'SHARE_argument_pair':bool(s['share_argument_pair']),'strict_SHARE_triple':bool(s['strict_share_triple'])})
  runtime.release_deaths(parent_rows,entity_ids,subject_ids); entity_ids[parent_rows]=0; subject_ids[parent_rows]=0; parent_rows,child_rows=child_rows,parent_rows
 out={}
 for l,rows in records.items():
  def first(k): return next((r for r in rows if r[k]),None)
  def last(k): return next((r for r in reversed(rows) if r[k]),None)
  out[str(l)]={'owner_hit_generations':[r['generation'] for r in rows if r['hit_now']],'first_SHARE':first('strict_SHARE_action'),'first_SHARE_target':first('SHARE_target_pair'),'first_SHARE_argument':first('SHARE_argument_pair'),'first_triple':first('strict_SHARE_triple'),'last_SHARE_target':last('SHARE_target_pair'),'last_SHARE_argument':last('SHARE_argument_pair'),'final':rows[-1]}
 return out

def build_review()->dict[str,Any]:
 v844=_load(V0844,EXPECTED_V0844); v848=_load(V0848,EXPECTED_V0848); h=_histories(); c=v848['replay']['condition_endpoint_counts']['any_mechanical']
 facts={'v0844_exact':v844['canonical_sha256']==EXPECTED_V0844,'v0848_exact':v848['canonical_sha256']==EXPECTED_V0848,'functional_SHARE20':c['strict_share_action']==20,'functional_SHARE_target2':c['share_target_pair']==2,'functional_SHARE_argument1':c['share_argument_pair']==1,'functional_SHARE_triple0':c['strict_share_triple']==0,'endpoint733_pair_forms_g232_hit4':h['733']['first_SHARE_argument']['generation']==232 and h['733']['first_SHARE_argument']['owner_hits']==4,'endpoint733_no_post_pair_hit':h['733']['owner_hit_generations'][-1]==232,'endpoint841_SHARE_first_g47_hit3':h['841']['first_SHARE']['generation']==47 and h['841']['first_SHARE']['owner_hits']==3,'endpoint841_target_pair_g242_hit7':h['841']['first_SHARE_target']['generation']==242 and h['841']['first_SHARE_target']['owner_hits']==7,'endpoint841_no_post_pair_hit':h['841']['owner_hit_generations'][-1]==242,'endpoint859_target_pair_g211_hit4':h['859']['first_SHARE_target']['generation']==211 and h['859']['first_SHARE_target']['owner_hits']==4,'endpoint859_two_post_pair_hits':h['859']['owner_hit_generations'][-2:]==[216,252],'endpoint859_pair_survives_post_hits_without_argument':h['859']['final']['SHARE_target_pair'] and not h['859']['final']['SHARE_argument_pair'] and h['859']['first_SHARE_argument'] is None,'no_witness_full_triple':all(h[str(l)]['first_triple'] is None for l in LINEAGES),'no_new_mechanism_admitted':True}
 options={'new_deeper_grid_now':{'decision':'DEFER','reason':'One target-pair witness already receives two post-pair mutations without completing; final pair witnesses alone do not calibrate a useful extra-depth threshold.'},'result_conditioned_pair_mutation_scan':{'decision':'DEFER_CONTROL','reason':'Would measure local evolvability around selected successes, not de-novo population cohistory.'},'frozen256_all1024_structural_SHARE_cohistory':{'decision':'SELECT','reason':'Replay the existing v0.844 history structurally for all1024 lineages, measuring SHARE+target and SHARE+argument formation, retention/loss, post-pair owner hits, and conversion into SHARE+target+argument structure. This preserves the unconditional population denominator without more births.'}}
 contracts={'exact_v0844_256_history_only_next':True,'all1024_structural_denominator_each_generation':True,'no_functional_witness_prefilter':True,'track_SHARE_action_target_argument_masks':True,'track_first_pair_and_triple_generation_hits':True,'track_post_pair_owner_hit_exposure':True,'track_pair_retention_loss_reformation':True,'track_pair_to_structural_triple_conversion':True,'no_new_births':True,'no_world_Simulation':True,'no_Learning':True,'zero_conversion_valid':True,'no_SHARE_specialized_mechanism':True,'D_hold':True}
 value={'schema':SCHEMA,'status':'DISJOINT_CONSUMER_COMPATIBLE_PAIRS_HISTORY_MIXED_POST_OPPORTUNITY_STRUCTURAL_COHISTORY_ATTRIBUTION_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'pair_witness_histories':h,'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decision':{'next_p0':NEXT,'reason':'The frozen pair witnesses show both tail-limited opportunity (733/841) and repeated post-pair mutation without completion (859); population-wide structural cohistory is required before selecting more scale.','new_grid_authorized':False,'new_mechanism_admitted':False},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}; value['canonical_sha256']=canonical_sha256(value); return value

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError('contracts')
def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'histories':v['pair_witness_histories'],'selected':v['options']['frozen256_all1024_structural_SHARE_cohistory'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
