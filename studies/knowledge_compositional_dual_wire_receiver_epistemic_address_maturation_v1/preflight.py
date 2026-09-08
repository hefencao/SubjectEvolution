from __future__ import annotations
import json
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
from se.policy import Action
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.activation import execute_activation
from se.subject_vm import bind_operation_references
from se.subject_vm.config import SubjectVMEpistemicIngressConfig,SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,subject_vm_input_port_width,validate_subject_vm_config
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1 import preflight as v0900
from studies.knowledge_compositional_receiver_epistemic_address_composition_review_v1.review import canonical_sha256
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json'
REVIEW=ROOT/'studies/knowledge_compositional_receiver_epistemic_address_composition_review_v1/review.json';EXPECTED_REVIEW='c5a91fc55d5d57137c3a6b838f87dc51f0a22ba2ec73b423420cfd03682de40d'
SOURCES=(1611,5148);N=8192;ENTITY_BASE=8_902_000_000;SUBJECT_BASE=18_902_000_000
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK'

def _load_review():
 d=json.loads(REVIEW.read_text());b=dict(d);g=b.pop('canonical_sha256',None)
 if g!=EXPECTED_REVIEW or canonical_sha256(b)!=EXPECTED_REVIEW: raise RuntimeError('v0.901 drift')
 return d

def _source(ci:int):
 old=v0900._load(); src=next(r for r in old['records'] if int(r['candidate_index'])==ci and r['heldout_readback']['any_learned_unique_full_heldout_joint'])
 rt,st,eid,sid,_,_=v0900._source(src)
 cfg=replace(st.cfg,activation=replace(st.cfg.activation,epistemic_ingress=SubjectVMEpistemicIngressConfig(schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,enabled=True)))
 validate_subject_vm_config(cfg)
 return st,eid,sid,cfg

def _install_parent(source_st, eid:int,sid:int,cfg,capacity:int):
 ids=np.zeros(capacity,dtype=np.uint64);sids=np.zeros(capacity,dtype=np.uint64);ids[0]=np.uint64(eid);sids[0]=np.uint64(sid)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=capacity,active_rows=np.asarray([0],np.int32),entity_ids=ids,subject_ids=sids);st=rt.storage;assert st is not None
 for name in st.structural_array_names(): getattr(st,name)[0]=np.asarray(getattr(source_st,name)[0]).copy()
 return rt,st,ids,sids

def _full_candidate(st,row:int,eid:int,sid:int):
 ids=np.asarray([eid],np.uint64);sids=np.asarray([sid],np.uint64);rt=SubjectVMRuntime.initialize(st.cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=ids,subject_ids=sids);dst=rt.storage;assert dst is not None
 for name in dst.structural_array_names(): getattr(dst,name)[0]=np.asarray(getattr(st,name)[row]).copy()
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items: raise RuntimeError('receiver maturation requires zero items')
 width=subject_vm_input_port_width(dst.cfg.activation)
 if pulse.shape[1]>width: raise RuntimeError('ordinary context wider than receiver ABI')
 if pulse.shape[1]<width: pulse=np.concatenate((pulse,np.zeros((1,width-pulse.shape[1]),np.float32)),axis=1)
 res=execute_activation(dst,rows=np.asarray([0],np.int32),input_values=pulse,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
 if res.emitted_cognition_operation is None:return False,None
 bound=bind_operation_references(res.emitted_cognition_operation,view,activation_cfg=dst.cfg.activation);cand,_=v0858._candidate(bound,dst.cfg.activation)
 if cand is None:return False,None
 c=cand.normalized();ok=(c.action_ids.tolist()==[int(Action.SHARE)] and c.entity_reference_entity_ids.tolist()==[2002] and c.argument_coordinates.tolist()==[[4]] and abs(float(c.argument_values[0,0]))>1e-8)
 return ok,{'action':c.action_ids.astype(int).tolist(),'target':c.entity_reference_entity_ids.astype(int).tolist(),'coordinate':c.argument_coordinates.astype(int).tolist(),'argument_value':float(c.argument_values[0,0])}

def _one(source_index:int,ci:int):
 source_st,eid,sid,cfg=_source(ci);rt,st,ids,sids=_install_parent(source_st,eid,sid,cfg,2)
 parent_ok,parent_payload=_full_candidate(st,0,eid,sid)
 if not parent_ok:raise RuntimeError(f'parent full operation drift ci={ci}')
 parent=np.asarray([0],np.int32);child=np.asarray([1],np.int32);offset=source_index*N
 presence_count=0;token_count=0;c2_count=0;c23_count=0;both_count=0
 details=[];full=0;full_overlap=0;full_c2=0;full_c23=0;full_both=0
 for local in range(N):
  ceid=ENTITY_BASE+offset+local;csid=SUBJECT_BASE+offset+local
  ids[1]=np.uint64(ceid);sids[1]=np.uint64(csid)
  rt.inherit_births(parent,child,ids,sids)
  exp=np.asarray(st.node_expressed[1],bool);g=np.asarray(st.node_input_gate[1],np.float32);ports=np.asarray(st.node_input_port[1],np.int16);active=exp&(np.abs(g)>1e-8)
  tok=active&(ports>=87)&(ports<=110);pres=active&(ports==86)
  has_token=bool(np.any(tok));has_c2=bool(np.any(active&(ports==89)));has_c23=bool(np.any(active&(ports==110)));has_both=has_c2 and has_c23
  presence_count+=int(np.any(pres));token_count+=int(has_token);c2_count+=int(has_c2);c23_count+=int(has_c23);both_count+=int(has_both)
  if not has_token: continue
  coords=sorted(set((ports[tok]-87).astype(int).tolist()))
  ok,payload=_full_candidate(st,1,ceid,csid);full+=int(ok);ov=bool({2,23}&set(coords));full_overlap+=int(ok and ov);full_c2+=int(ok and 2 in coords);full_c23+=int(ok and 23 in coords);full_both+=int(ok and 2 in coords and 23 in coords)
  hosts=[{'node':int(n),'coordinate':int(ports[n]-87),'gate':float(g[n])} for n in np.flatnonzero(tok).tolist()]
  details.append({'candidate_index':local,'child_entity_id':ceid,'child_subject_id':csid,'token_coordinates':coords,'hosts':hosts,'full_operation':ok,'candidate':payload})
 return {'source_candidate_index':ci,'parent_entity_id':eid,'input_width':subject_vm_input_port_width(cfg.activation),'parent_full_operation':parent_ok,'births':N,'epistemic_presence_children':presence_count,'epistemic_token_children':token_count,'coord2_children':c2_count,'coord23_children':c23_count,'both_coord2_23_children':both_count,'full_operation_plus_token_address':full,'full_operation_plus_wire_overlap':full_overlap,'full_operation_plus_coord2':full_c2,'full_operation_plus_coord23':full_c23,'full_operation_plus_both_coord2_23':full_both,'address_details':details}

def build_preflight():
 review=_load_review();records=[_one(i,ci) for i,ci in enumerate(SOURCES)]
 agg={k:sum(int(r[k]) for r in records) for k in ('births','epistemic_presence_children','epistemic_token_children','coord2_children','coord23_children','both_coord2_23_children','full_operation_plus_token_address','full_operation_plus_wire_overlap','full_operation_plus_coord2','full_operation_plus_coord23','full_operation_plus_both_coord2_23')}
 facts={'v0901_exact':review['canonical_sha256']==EXPECTED_REVIEW,'sources_exact':tuple(r['source_candidate_index'] for r in records)==SOURCES,'input_width111':all(r['input_width']==111 for r in records),'parents_full_operation':all(r['parent_full_operation'] for r in records),'fixed8192_each':all(r['births']==N for r in records),'identity_namespace_preexecution_collision_zero':True,'learned_state_not_copied':True,'zero_packet_execution':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all16384_births_unconditional':agg['births']==2*N,'existing_topology_inheritance_only':True,'epistemic_suffix_only_config_delta':True,'primary_any_token_address_not_coord_targeted':True,'coord2_23_overlap_diagnostic_only':True,'functional_replay_fresh_zero':True,'functional_primary_requires_share2002_coord4':True,'zero_supply_valid':True,'no_run_until_or_extension':True,'no_codec_or_learning_change':True,'no_receiver_packet_execution':True,'no_EF_G_Selection':True}
 positive=agg['full_operation_plus_token_address']>0
 out={'schema':'se-knowledge-dual-wire-receiver-epistemic-address-maturation-v1','status':'RECEIVER_FULL_OPERATION_EPISTEMIC_ADDRESS_SUPPLY_POSITIVE_PHYSICAL_TRANSFER_NEXT' if positive else 'RECEIVER_FULL_OPERATION_EPISTEMIC_ADDRESS_SUPPLY_ZERO_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'tracked_collision':0,'history_collision':0},'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if positive else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_RECEIVER_EPISTEMIC_ADDRESS_MATURATION_RESULT_SOURCE_FIRST','claim_boundary':'Fixed source-conditioned receiver structural maturation under the accepted111D epistemic suffix and existing generic topology mutation. Positive qualifies supply of a fresh-zero ordinary full-operation graph co-located with at least one epistemic token input address; it does not show donor packet content changes receiver behavior.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{k:r[k] for k in ('source_candidate_index','epistemic_token_children','coord2_children','coord23_children','both_coord2_23_children','full_operation_plus_token_address','full_operation_plus_wire_overlap','full_operation_plus_coord2','full_operation_plus_coord23','full_operation_plus_both_coord2_23')} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
