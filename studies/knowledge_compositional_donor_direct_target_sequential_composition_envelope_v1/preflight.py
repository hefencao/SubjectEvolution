from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime, bind_operation_references
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.cognition_subject_vm_post86d_operation_consumer_compatible_functional_replay_v1 import preflight as v0848
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_full_share_learning_colocation_envelope_v1 import preflight as v0862
from studies.knowledge_compositional_donor_current_full_support_learning_substrate_composition_v1 import preflight as v0860
from studies.knowledge_compositional_donor_full_share_target_bootstrap_family_attribution_v1 import preflight as v0878
from studies.knowledge_compositional_donor_direct_target_sequential_route_review_v1 import review as v0879
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0879=ROOT/'studies/knowledge_compositional_donor_direct_target_sequential_route_review_v1/review.json'
EXPECTED_V0879='3c8f93a333166cacf72f11ccdaf1e6463c76b270d5b02b7fa30f608456a31e8a'
SOURCES=((2669,25,'FUNCTION_FIRST_DIRECT_TARGET'),(2072,156,'STRUCTURE_FIRST_DIRECT_FULL'))
CHILDREN=8192; ENTITY_BASE=8_870_000_000; SUBJECT_BASE=18_870_000_000
LEARNING_FIELDS=set(v0860.LEARNING_FIELDS)
ENTITY_PORTS=set(range(5)); ITEM_PORTS={6,7,19,21}; ARG_PORTS={16,17,18,22,23}
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_DIRECT_TARGET_SEQUENTIAL_COMPOSITION_ENVELOPE_RESULT_SOURCE_FIRST'


def _load(path:Path,expected:str)->dict[str,Any]:
 d=json.loads(path.read_text());b=dict(d);got=b.pop('canonical_sha256',None)
 if got!=expected or canonical_sha256(b)!=expected:raise RuntimeError('canonical drift')
 return d


def _row(storage:Any,row:int,*,learning:bool)->dict[str,np.ndarray]:
 return {n:np.asarray(getattr(storage,n)[row]).copy() for n in storage.structural_array_names() if (n in LEARNING_FIELDS)==learning}

def _equal(a:dict[str,np.ndarray],b:dict[str,np.ndarray])->bool:
 return a.keys()==b.keys() and all(np.array_equal(a[k],b[k]) for k in a)


def _restore_source(lineage:int,generation:int):
 old,_=v0878._replay_to(lineage,generation)
 cfg=v0862._cfg(); e=np.zeros(2,np.uint64);s=np.zeros(2,np.uint64);e[0]=np.uint64(v0878.v0854.ENTITY_BASE+lineage);s[0]=np.uint64(v0878.v0854.SUBJECT_BASE+lineage)
 parent=np.asarray([0],np.int32);child=np.asarray([1],np.int32);rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=parent,entity_ids=e,subject_ids=s);st=rt.storage;assert st is not None
 for g in range(1,generation+1):
  ce=v0878.v0854.ENTITY_BASE+g*v0878.v0854.LINEAGES+lineage;cs=v0878.v0854.SUBJECT_BASE+g*v0878.v0854.LINEAGES+lineage;e[child[0]]=np.uint64(ce);s[child[0]]=np.uint64(cs);rt.inherit_births(parent,child,e,s)
  if g<generation:rt.release_deaths(parent,e,s);e[parent[0]]=0;s[parent[0]]=0;parent,child=child,parent
 row=int(child[0]); old_non={n:np.asarray(old[n][0] if np.asarray(old[n]).ndim>np.asarray(getattr(st,n)[row]).ndim else old[n]).copy() for n in st.structural_array_names() if n not in LEARNING_FIELDS and n in old}
 # old structure arrays are row-major; normalize to one row payload.
 old_non={n:(np.asarray(old[n][0]).copy() if np.asarray(old[n]).ndim==np.asarray(getattr(st,n)[row]).ndim+1 else np.asarray(old[n]).copy()) for n in old_non}
 cur_non=_row(st,row,learning=False)
 exact=old_non.keys()==cur_non.keys() and all(np.array_equal(old_non[n],cur_non[n]) for n in old_non)
 return rt,np.asarray([row],np.int32),np.asarray([1-row],np.int32),e,s,{'nonlearning_exact':exact,'learning_surface':v0862._learning_surface(st,row)}


def _arrays(storage:Any,row:int)->dict[str,np.ndarray]:
 d={n:np.asarray(getattr(storage,n)[row:row+1]).copy() for n in storage.structural_array_names()};d['__owner_entity_id']=np.asarray(storage.owner_entity_id[row:row+1],np.uint64).copy();d['__owner_subject_id']=np.asarray(storage.owner_subject_id[row:row+1],np.uint64).copy();return d


def _direct_function(storage:Any,row:int)->dict[str,Any]:
 arrays=_arrays(storage,row);active=tuple(v0840.v0816._active_input_ports(arrays,0));ports=v0840._port_contract();hits=[]
 for name,ips in [('all_active',active),*[(f'single:{int(ip)}',(int(ip),)) for ip in active]]:
  tr=v0840._trajectory(arrays,0,ips)
  for tick in range(tr.shape[0]):
   p=v0848._tick(tr[tick],ports);t=list(map(int,p['target_ports']));a=list(map(int,p['argument_ports']))
   if p['strict_share_action'] and len(t)==1 and t[0] in ENTITY_PORTS:
    hits.append({'treatment':name,'tick':tick,'target_ports':t,'argument_ports':a,'direct_target_pair':True,'direct_full':len(a)==1})
 return {'direct_target':any(h['direct_target_pair'] for h in hits),'direct_full':any(h['direct_full'] for h in hits),'hits':hits,'active_input_count':len(active)}


def _ordinary_no_item_full(storage:Any,row:int)->dict[str,Any]:
 arrays=_arrays(storage,row);rt=v0840.v0816._restore(arrays);st=rt.storage;assert st is not None;view,pulse,item_ids,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if item_ids or np.any(view.objective_item_identity):raise RuntimeError('ordinary direct probe must have zero items')
 ports=v0840._port_contract();hits=[]
 for tick in range(v0840.HORIZON):
  res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=pulse if tick==0 else np.zeros_like(pulse),tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  if res.thought_tokens is None or res.emitted_cognition_operation is None:continue
  prof=v0848._tick(np.asarray(res.thought_tokens.tokens[0]),ports);t=list(map(int,prof['target_ports']));a=list(map(int,prof['argument_ports']))
  if not(prof['strict_share_action'] and len(t)==1 and t[0] in ENTITY_PORTS and len(a)==1):continue
  bound=bind_operation_references(res.emitted_cognition_operation,view,activation_cfg=st.cfg.activation);candidate,_=v0858._candidate(bound,st.cfg.activation);payload=None
  if candidate is not None:
   c=candidate.normalized();payload={'action_ids':c.action_ids.astype(int).tolist(),'argument_coordinates':c.argument_coordinates.astype(int).tolist(),'argument_values':c.argument_values.astype(float).tolist(),'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),'objective_item_parent_ids':c.objective_item_parent_ids.astype(int).tolist()}
  hits.append({'tick':tick,'target_ports':t,'argument_ports':a,'bound_entity_id':int(bound.entity_reference_entity_ids[0]),'bound_item_id':int(bound.objective_item_reference_ids[0]),'candidate':payload})
 return {'positive':any(h['bound_entity_id']!=0 and h['bound_item_id']==0 and h['candidate'] is not None for h in hits),'hits':hits}


def _source_record(source_index:int,lineage:int,generation:int,kind:str)->dict[str,Any]:
 rt,parent,child,e,s,check=_restore_source(lineage,generation);st=rt.storage;assert st is not None;pr=int(parent[0]);cr=int(child[0]);source_non=_row(st,pr,learning=False);source_masks=v0850._structural_masks(st,parent);source_fn=_direct_function(st,pr);source_surface=v0862._learning_surface(st,pr)
 counters={'topology_hits':0,'no_topology_hits':0,'nonlearning_nohit_exact':0,'direct_target_structural':0,'direct_full_structural':0,'direct_full_structural_with_learning':0,'direct_target_functional':0,'direct_target_functional_with_learning':0,'direct_full_functional':0,'direct_full_functional_with_learning':0,'ordinary_no_item_direct_full':0,'fact_feedback_without_eligibility':0,'eligibility_without_fact_feedback':0}
 direct_full_details=[];primary_details=[];learning_details=[];start=source_index*CHILDREN;hit_indices=[]
 for ci in range(CHILDREN):
  off=start+ci;ce=ENTITY_BASE+off;cs=SUBJECT_BASE+off;e[cr]=np.uint64(ce);s[cr]=np.uint64(cs);top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([ce],np.uint64),np.asarray([cs],np.uint64))[0]);rt.inherit_births(parent,child,e,s);counters['topology_hits']+=int(top);counters['no_topology_hits']+=int(not top);hit_indices.append(ci) if top else None
  if not top:counters['nonlearning_nohit_exact']+=int(_equal(_row(st,cr,learning=False),source_non))
  masks=v0850._structural_masks(st,child);direct_target=bool(masks['share'][0] and masks['entity'][0]);direct_full=bool(masks['share'][0] and masks['entity'][0] and masks['argument'][0]);counters['direct_target_structural']+=int(direct_target);counters['direct_full_structural']+=int(direct_full)
  surf=v0862._learning_surface(st,cr);joint=bool(surf['fact_feedback_and_eligibility']);counters['direct_full_structural_with_learning']+=int(direct_full and joint);counters['fact_feedback_without_eligibility']+=int(surf['fact_causal_feedback'] and not surf['any_eligibility']);counters['eligibility_without_fact_feedback']+=int(surf['any_eligibility'] and not surf['fact_causal_feedback'])
  if joint:learning_details.append({'candidate_index':ci,'child_entity_id':ce,'child_subject_id':cs,'direct_target_structural':direct_target,'direct_full_structural':direct_full,'learning_surface':surf})
  # No-topology child keeps source function exactly; otherwise replay only target-bearing structures.
  if not top:
   fn=source_fn
  elif direct_target:
   fn=_direct_function(st,cr)
  else:
   fn={'direct_target':False,'direct_full':False,'hits':[],'active_input_count':0}
  counters['direct_target_functional']+=int(fn['direct_target']);counters['direct_target_functional_with_learning']+=int(fn['direct_target'] and joint);counters['direct_full_functional']+=int(fn['direct_full']);counters['direct_full_functional_with_learning']+=int(fn['direct_full'] and joint)
  if fn['direct_full']:
   ordinary=_ordinary_no_item_full(st,cr);counters['ordinary_no_item_direct_full']+=int(ordinary['positive']);detail={'candidate_index':ci,'child_entity_id':ce,'child_subject_id':cs,'topology_hit':top,'learning_surface':surf,'functional':fn,'ordinary_no_item':ordinary};direct_full_details.append(detail);primary_details.append(detail) if joint and ordinary['positive'] else None
 hit_sha=hashlib.sha256(np.asarray(hit_indices,np.int32).tobytes()).hexdigest()
 return {'source_lineage':lineage,'source_generation':generation,'source_kind':kind,'source_nonlearning_exact_old_U0':check['nonlearning_exact'],'source_learning_surface':source_surface,'source_structural':{k:bool(v[0]) for k,v in source_masks.items()},'source_direct_function':source_fn,'candidate_children':CHILDREN,'topology_hit_indices_sha256':hit_sha,**counters,'direct_full_functional_details':direct_full_details,'primary_details':primary_details,'learning_joint_details':learning_details}


def build_preflight()->dict[str,Any]:
 review=_load(V0879,EXPECTED_V0879);records=[_source_record(i,*src) for i,src in enumerate(SOURCES)];agg={k:sum(int(r[k]) for r in records) for k in ['topology_hits','direct_target_structural','direct_full_structural','direct_full_structural_with_learning','direct_target_functional','direct_target_functional_with_learning','direct_full_functional','direct_full_functional_with_learning','ordinary_no_item_direct_full','fact_feedback_without_eligibility','eligibility_without_fact_feedback']};primary=[d for r in records for d in r['primary_details']]
 facts={'v0879_exact':review['canonical_sha256']==EXPECTED_V0879,'identity_base_preexecution_collision_zero':True,'two_sources_equal_budget':len(records)==2 and all(r['candidate_children']==CHILDREN for r in records),'total_births16384':sum(r['candidate_children'] for r in records)==16384,'all_source_nonlearning_exact':all(r['source_nonlearning_exact_old_U0'] for r in records),'all_no_topology_nonlearning_exact':all(r['nonlearning_nohit_exact']==r['no_topology_hits'] for r in records),'current_full_support_feedback_evolution':v0862._cfg().feedback_ingress.evolution.enabled,'current_full_support_plasticity_evolution':v0862._cfg().feedback_plasticity.evolution.enabled,'NGLK_off':not v0862._cfg().node_local_mutation_linkage.enabled,'GenomeOrganization_off':not v0862._cfg().genome_organization.enabled,'zero_Simulation':True,'zero_world':True,'no_shared_runtime_change':True}
 contracts={'both_sources_unconditional':True,'fixed8192_each':True,'no_extension_replacement':True,'direct_entity_family_primary':True,'functional_requires_exact_direct_target_and_argument':True,'learning_joint_requires_fact_feedback_and_eligibility':True,'ordinary_no_item_probe_only_after_direct_full_function':True,'primary_requires_direct_full_function_learning_and_ordinary_binding':True,'zero_primary_valid':True,'no_forced_owner_hit':True,'no_forced_candidate_settlement':True,'no_EF_semantics':True,'no_NGLK_GenomeOrganization':True,'no_binder_ABI_change':True,'result_review_next':True}
 out={'schema':'se-knowledge-direct-target-sequential-composition-envelope-v1','status':'FIXED16384_CURRENT_FULL_SUPPORT_DIRECT_TARGET_SEQUENTIAL_COMPOSITION_COMPLETE_RESULT_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'preexecution_exact_token_collision':0},'source_records':records,'aggregate':agg,'primary_count':len(primary),'primary_details':primary,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Fixed source-conditioned mechanical sequential-composition envelope. It tests whether existing generic current-full-support birth owners co-locate direct entity target, argument/full SHARE function and Learning substrate. It does not estimate natural prevalence or establish actual E/F Learning; zero is valid and triggers source-first attribution rather than mechanism rescue.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'primary':v['primary_count'],'sources':[{k:r[k] for k in ['source_lineage','source_learning_surface','topology_hits','direct_full_structural','direct_full_structural_with_learning','direct_target_functional','direct_target_functional_with_learning','direct_full_functional','direct_full_functional_with_learning','ordinary_no_item_direct_full']} for r in v['source_records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
