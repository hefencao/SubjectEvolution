from __future__ import annotations
from collections import Counter
from dataclasses import asdict
import hashlib, json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import SubjectVMRuntime
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_share_structural_to_functional_cohistory_attribution_v1 import preflight as v0852
from studies.cognition_subject_vm_post86d_full_share_zero_result_review_v1 import review as v0855
from studies.cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1 import preflight as v0856
from studies.knowledge_compositional_donor_learning_substrate_profile_review_v1 import review as v0859
from studies.knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1 import preflight as v0860
from studies.knowledge_compositional_donor_operation_learning_colocation_review_v1 import review as v0861
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
V0861=ROOT/'studies/knowledge_compositional_donor_operation_learning_colocation_review_v1/review.json'
V0855=ROOT/'studies/cognition_subject_vm_post86d_full_share_zero_result_review_v1/review.json'
V0856=ROOT/'studies/cognition_subject_vm_post86d_full_share_generic_mutation_envelope_v1/preflight.json'
EXPECTED_V0861='70441657bf8b200f8cd8220fdae9b656cfcca2456d3bcabf33a0064c565324f3'
EXPECTED_V0855='9f16233c640bddc94ab12d5ed9d7202d523719faf289e6b2c95524596e03be23'
EXPECTED_V0856='a998988db8ee04d8a9029254a37033ebe8783aac28906da5983b202193753061'
SCHEMA='se-knowledge-compositional-donor-full-share-learning-colocation-envelope-v1'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_FULL_SHARE_LEARNING_SUBSTRATE_COLOCATION_ENVELOPE_RESULT_SOURCE_FIRST'
LEARNING_FIELDS=set(v0860.LEARNING_FIELDS)
SOURCES=5
CHILDREN_PER_SOURCE=8192

def _load(path:Path, expected:str)->dict[str,Any]:
 d=json.loads(path.read_text()); body=dict(d); got=body.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(body)!=expected: raise RuntimeError(f'canonical drift: {path}')
 return d

def _cfg():
 current,_,candidate=v0859.candidate_current_full_support_config()
 if asdict(candidate.topology_evolution)!=asdict(current.topology_evolution): raise RuntimeError('topology config drift')
 if candidate.node_local_mutation_linkage.enabled or candidate.genome_organization.enabled: raise RuntimeError('assistance forbidden')
 return candidate

def _source_identity(lineage:int,generation:int)->tuple[int,int]:
 offset=generation*v0855.LINEAGES+lineage
 return v0855.ENTITY_BASE+offset,v0855.SUBJECT_BASE+offset

def _row_arrays(storage:Any,row:int,*,learning:bool)->dict[str,np.ndarray]:
 names=[n for n in storage.structural_array_names() if (n in LEARNING_FIELDS)==learning]
 return {n:np.asarray(getattr(storage,n)[row]).copy() for n in names}

def _json_arrays(source:dict[str,Any],storage:Any,*,learning:bool)->dict[str,np.ndarray]:
 return {n:np.asarray(raw,dtype=getattr(storage,n).dtype) for n,raw in source.items() if (n in LEARNING_FIELDS)==learning}

def _equal(a:dict[str,np.ndarray],b:dict[str,np.ndarray])->bool:
 return a.keys()==b.keys() and all(np.array_equal(a[k],b[k]) for k in a)

def _learning_surface(storage:Any,row:int)->dict[str,Any]:
 s=v0860._surface(storage,np.asarray([row],dtype=np.int32))
 return {
  'any_feedback':s['subjects_with_any_feedback']==1,
  'fact_causal_feedback':s['subjects_with_fact_causal_feedback']==1,
  'node_eligibility':s['subjects_with_node_eligibility']==1,
  'edge_eligibility':s['subjects_with_edge_eligibility']==1,
  'any_eligibility':s['subjects_with_any_eligibility']==1,
  'any_feedback_and_eligibility':s['subjects_with_any_feedback_and_eligibility']==1,
  'fact_feedback_and_eligibility':s['subjects_with_fact_feedback_and_eligibility']==1,
 }

def _restore_lineage(lineage:int,generation:int,source:dict[str,Any])->tuple[SubjectVMRuntime,np.ndarray,np.ndarray,np.ndarray,np.ndarray,dict[str,Any]]:
 cfg=_cfg(); parent=np.asarray([0],np.int32); child=np.asarray([1],np.int32)
 e=np.zeros(2,np.uint64); s=np.zeros(2,np.uint64)
 e[0]=np.uint64(v0855.ENTITY_BASE+lineage); s[0]=np.uint64(v0855.SUBJECT_BASE+lineage)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=parent,entity_ids=e,subject_ids=s)
 st=rt.storage
 if st is None: raise RuntimeError('storage required')
 for g in range(1,generation+1):
  ce,cs=_source_identity(lineage,g); e[int(child[0])]=np.uint64(ce); s[int(child[0])]=np.uint64(cs)
  rt.inherit_births(parent,child,e,s)
  if g<generation:
   rt.release_deaths(parent,e,s); e[int(parent[0])]=0; s[int(parent[0])]=0; parent,child=child,parent
 row=int(child[0])
 frozen_nonlearning=_json_arrays(source,st,learning=False); got_nonlearning=_row_arrays(st,row,learning=False)
 nonlearning_exact=_equal(frozen_nonlearning,got_nonlearning)
 masks=v0850._structural_masks(st,np.asarray([row],np.int32))
 if not bool(masks['share_triple'][0]): raise RuntimeError(f'lineage {lineage} lost frozen full triple')
 surface=_learning_surface(st,row)
 return rt,np.asarray([row],np.int32),np.asarray([1-row],np.int32),e,s,{'nonlearning_exact':nonlearning_exact,'learning_surface':surface}

def _functional(storage:Any,row:int)->tuple[bool,bool,int]:
 arrays=v0799._structure_arrays_from_storage(storage,np.asarray([row],np.int32)) if hasattr(v0799,'_structure_arrays_from_storage') else None
 # Current helper takes a runtime, so use the same structure extraction pattern as v0.856.
 if arrays is None:
  # create one-row dict manually from storage structural authority
  arrays={n:np.asarray(getattr(storage,n)[row:row+1]).copy() for n in storage.structural_array_names()}
 arrays['__owner_entity_id']=np.asarray(storage.owner_entity_id[row:row+1],np.uint64).copy()
 arrays['__owner_subject_id']=np.asarray(storage.owner_subject_id[row:row+1],np.uint64).copy()
 any_mech,all_active,n=v0852._functional_state(arrays,0,v0852.v0848.v0840._port_contract())
 return bool(any_mech['share_triple']),bool(all_active['share_triple']),int(n)

def _source_record(source_index:int,lineage:int,generation:int,source:dict[str,Any],frozen_env:dict[str,Any])->dict[str,Any]:
 rt,parent,child,e,s,parent_check=_restore_lineage(lineage,generation,source); st=rt.storage; assert st is not None
 parent_row=int(parent[0]); child_row=int(child[0])
 parent_entity=int(st.owner_entity_id[parent_row]); parent_subject=int(st.owner_subject_id[parent_row])
 pe,ps=_source_identity(lineage,generation)
 if (parent_entity,parent_subject)!=(pe,ps): raise RuntimeError('source identity drift')
 parent_functional,parent_all,parent_inputs=_functional(st,parent_row)
 hit_indices=[]; no_hits=retained=lost=functional=functional_all=0
 structural_learning=0; primary=0; primary_all=0; fact_without_elig=0; elig_without_fact=0
 functional_details=[]; primary_details=[]
 start=source_index*CHILDREN_PER_SOURCE
 nonlearning_nohit_exact=0
 for ci in range(CHILDREN_PER_SOURCE):
  off=start+ci; ce=v0856.ENTITY_BASE+off; cs=v0856.SUBJECT_BASE+off
  e[child_row]=np.uint64(ce); s[child_row]=np.uint64(cs)
  topology_hit=bool(v0799._owner_hit_mask(rt,parent,np.asarray([ce],np.uint64),np.asarray([cs],np.uint64))[0])
  rt.inherit_births(parent,child,e,s)
  child_nonlearning=_row_arrays(st,child_row,learning=False)
  source_nonlearning=_row_arrays(st,parent_row,learning=False)
  if not topology_hit:
   no_hits+=1; nonlearning_nohit_exact+=int(_equal(child_nonlearning,source_nonlearning))
  else: hit_indices.append(ci)
  masks=v0850._structural_masks(st,child)
  triple=bool(masks['share_triple'][0])
  if topology_hit:
   retained+=int(triple); lost+=int(not triple)
  surf=_learning_surface(st,child_row)
  if triple and surf['fact_feedback_and_eligibility']: structural_learning+=1
  if surf['fact_causal_feedback'] and not surf['any_eligibility']: fact_without_elig+=1
  if surf['any_eligibility'] and not surf['fact_causal_feedback']: elig_without_fact+=1
  # No-topology-hit children keep the parent's entire non-Learning structure exact.
  # The parent is already qualified nonfunctional, while feedback/eligibility fields
  # do not participate in this fresh-zero ordinary-input functional replay.
  # Therefore only topology-hit retained triples require the expensive 8-tick replay.
  if not topology_hit or not triple: continue
  f,fa,n=_functional(st,child_row)
  if f:
   functional+=1; functional_all+=int(fa)
   detail={'candidate_index':ci,'child_entity_id':ce,'child_subject_id':cs,'all_active_functional':fa,'active_input_count':n,'learning_surface':surf}
   functional_details.append(detail)
   if surf['fact_feedback_and_eligibility']:
    primary+=1; primary_all+=int(fa); primary_details.append(detail)
 hit_hash=hashlib.sha256(np.asarray(hit_indices,np.int32).tobytes()).hexdigest()
 expected=frozen_env
 exact={
  'owner_hits':len(hit_indices)==expected['owner_hits'],
  'owner_hit_indices_sha256':hit_hash==expected['owner_hit_candidate_indices_sha256'],
  'no_hits':no_hits==expected['no_hits'],
  'nonlearning_nohit_exact':nonlearning_nohit_exact==no_hits,
  'triple_retained':retained==expected['hit_triple_retained'],
  'triple_lost':lost==expected['hit_triple_lost'],
  'functional_any':functional==expected['hit_functional_any'],
  'functional_all':functional_all==expected['hit_functional_all_active'],
  'functional_child_identities':[(x['candidate_index'],x['child_entity_id'],x['child_subject_id']) for x in functional_details]==[(x['candidate_index'],x['child_entity_id'],x['child_subject_id']) for x in expected['functional_details']],
 }
 return {
  'source_lineage':lineage,'first_full_triple_generation':generation,'source_entity_id':pe,'source_subject_id':ps,
  'source_nonlearning_exact_v0854':parent_check['nonlearning_exact'],'source_learning_surface':parent_check['learning_surface'],
  'source_functional_any':parent_functional,'source_functional_all_active':parent_all,'source_active_input_count':parent_inputs,
  'candidate_children':CHILDREN_PER_SOURCE,'topology_owner_hits':len(hit_indices),'hit_triple_retained':retained,'hit_triple_lost':lost,
  'structural_triple_with_learning':structural_learning,'functional_full_share':functional,'functional_full_share_all_active':functional_all,
  'primary_functional_learning_colocation':primary,'primary_all_active_colocation':primary_all,
  'fact_feedback_without_eligibility_children':fact_without_elig,'eligibility_without_fact_feedback_children':elig_without_fact,
  'functional_details':functional_details,'primary_details':primary_details,'topology_nonregression':exact,'topology_nonregression_all':all(exact.values()),
 }

def build_preflight()->dict[str,Any]:
 review=_load(V0861,EXPECTED_V0861); v855=_load(V0855,EXPECTED_V0855); old=_load(V0856,EXPECTED_V0856)
 mini=v855['mini_history']; sources=mini['source_structural_arrays_at_first_triple']; lineages=sorted(map(int,sources))
 old_by={int(x['source_lineage']):x for x in old['source_records']}
 records=[]
 for i,lineage in enumerate(lineages):
  generation=int(mini['first_structural_generation'][str(lineage)])
  records.append(_source_record(i,lineage,generation,sources[str(lineage)],old_by[lineage]))
 primary_details=[x for r in records for x in r['primary_details']]
 functional_details=[x for r in records for x in r['functional_details']]
 parent_joint=[r['source_lineage'] for r in records if r['source_learning_surface']['fact_feedback_and_eligibility']]
 primary_sources=[r['source_lineage'] for r in records if r['primary_functional_learning_colocation']]
 facts={
  'v0861_exact':review['canonical_sha256']==EXPECTED_V0861,
  'v0855_exact':v855['canonical_sha256']==EXPECTED_V0855,
  'v0856_exact':old['canonical_sha256']==EXPECTED_V0856,
  'all_five_sources':len(records)==SOURCES,
  'all_source_nonlearning_exact':all(r['source_nonlearning_exact_v0854'] for r in records),
  'all_source_structural_full_share':all(not r['source_functional_any'] for r in records),
  'all_child_schedules_8192':all(r['candidate_children']==CHILDREN_PER_SOURCE for r in records),
  'candidate_births_40960':sum(r['candidate_children'] for r in records)==40960,
  'topology_nonregression_all_sources':all(r['topology_nonregression_all'] for r in records),
  'functional_children_exact_v0856':len(functional_details)==3,
  'no_Simulation':True,'no_Learning_activation':True,'no_fresh_science':True,'no_shared_runtime_change':True,
 }
 contracts={
  'all_five_sources_unconditional':True,'ancestry_identity_exact_v0854':True,'child_identity_exact_v0856':True,
  'current_full_support_config_only':True,'topology_nonregression_required':True,'primary_requires_same_child_functional_full_share':True,
  'primary_requires_fact_causal_feedback':True,'primary_requires_effective_local_eligibility':True,'zero_primary_valid':True,
  'no_topology_hit_functional_replay_inferred_from_exact_nonlearning_inheritance':True,'no_result_conditioned_extension':True,'no_source_replacement':True,'no_new_identity_schedule':True,'no_NGLK':True,'no_GenomeOrganization':True,
  'no_world':True,'no_learning':True,'no_fresh':True,'no_old_D_reentry':True,'do_not_claim_natural_prevalence':True,'result_review_next':True,
 }
 out={
  'schema':SCHEMA,'status':'ALL5_FIXED_FULL_SHARE_LEARNING_SUBSTRATE_COLOCATION_ENVELOPE_COMPLETE_RESULT_REVIEW_NEXT',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),
  'source_records':records,
  'aggregate':{
   'source_count':len(records),'ancestry_births':sum(r['first_full_triple_generation'] for r in records),'candidate_births':sum(r['candidate_children'] for r in records),
   'sources_with_parent_fact_learning_joint':len(parent_joint),'parent_fact_learning_joint_lineages':parent_joint,
   'topology_owner_hits':sum(r['topology_owner_hits'] for r in records),'hit_triple_retained':sum(r['hit_triple_retained'] for r in records),
   'structural_triple_with_learning_children':sum(r['structural_triple_with_learning'] for r in records),
   'functional_full_share_children':len(functional_details),'functional_full_share_sources':sum(r['functional_full_share']>0 for r in records),
   'primary_functional_learning_colocation_children':len(primary_details),'primary_functional_learning_colocation_sources':len(primary_sources),'primary_source_lineages':primary_sources,
  },
  'simulation_runs':0,'simulation_step_calls':0,'learning_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,
  'claim_boundary':'Fixed source-conditioned mechanical co-location envelope. Positive qualifies compatibility of existing generic operation and Learning substrates in the same source neighborhood; it does not estimate de-novo prevalence or establish actual Learning.',
 }
 out['canonical_sha256']=canonical_sha256(out); return out

def validate_preflight(v:dict[str,Any])->None:
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError('contract incomplete')

def main()->None:
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');
 print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{'lineage':r['source_lineage'],'parent_joint':r['source_learning_surface']['fact_feedback_and_eligibility'],'functional':r['functional_full_share'],'primary':r['primary_functional_learning_colocation']} for r in v['source_records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
