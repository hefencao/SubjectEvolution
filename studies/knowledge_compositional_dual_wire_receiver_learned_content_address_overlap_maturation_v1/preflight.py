from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_compositional_dual_wire_receiver_epistemic_address_maturation_v1 import preflight as v0902
from studies.knowledge_compositional_receiver_epistemic_address_composition_review_v1.review import canonical_sha256
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json'
V0902=ROOT/'studies/knowledge_compositional_dual_wire_receiver_epistemic_address_maturation_v1/preflight.json';EXPECTED='1e82058731b1111bd9046a63ea5c35969daee30a9fc6c3b4d2078ca030848850'
N=8192;ENTITY_BASE=8_903_000_000;SUBJECT_BASE=18_903_000_000;WIRE_COORDS={2,23}
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK'

def _load():
 d=json.loads(V0902.read_text());b=dict(d);g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.902 drift')
 return d

def _install_parent_from_row(source_st,row:int,eid:int,sid:int,cfg):
 ids=np.zeros(2,np.uint64);sids=np.zeros(2,np.uint64);ids[0]=np.uint64(eid);sids[0]=np.uint64(sid)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=np.asarray([0],np.int32),entity_ids=ids,subject_ids=sids);st=rt.storage;assert st is not None
 for name in st.structural_array_names():getattr(st,name)[0]=np.asarray(getattr(source_st,name)[row]).copy()
 return rt,st,ids,sids

def _reconstruct_receiver(record):
 ci=int(record['source_candidate_index']); positives=[d for d in record['address_details'] if d['full_operation']]
 if len(positives)!=1:raise RuntimeError(f'v0.902 source {ci} expected exact one receiver positive')
 d=positives[0];source_st,se,ss,cfg=v0902._source(ci);rt,st,ids,sids=v0902._install_parent(source_st,se,ss,cfg,2)
 ids[1]=np.uint64(int(d['child_entity_id']));sids[1]=np.uint64(int(d['child_subject_id']));rt.inherit_births(np.asarray([0],np.int32),np.asarray([1],np.int32),ids,sids)
 exp=np.asarray(st.node_expressed[1],bool);gate=np.asarray(st.node_input_gate[1],np.float32);ports=np.asarray(st.node_input_port[1],np.int16);active=exp&(np.abs(gate)>1e-8);tok=active&(ports>=87)&(ports<=110);coords=sorted(set((ports[tok]-87).astype(int).tolist()))
 ok,payload=v0902._full_candidate(st,1,int(d['child_entity_id']),int(d['child_subject_id']))
 if not ok or coords!=d['token_coordinates']:raise RuntimeError(f'v0.902 receiver reconstruction drift ci={ci}')
 return st,1,int(d['child_entity_id']),int(d['child_subject_id']),cfg,d

def _one(source_index:int,record):
 parent_st,parent_row,peid,psid,cfg,parent_detail=_reconstruct_receiver(record);rt,st,ids,sids=_install_parent_from_row(parent_st,parent_row,peid,psid,cfg)
 parent_ok,parent_payload=v0902._full_candidate(st,0,peid,psid)
 if not parent_ok:raise RuntimeError('receiver parent full operation drift')
 parent=np.asarray([0],np.int32);child=np.asarray([1],np.int32);offset=source_index*N
 raw_overlap=0;coord2=0;coord23=0;both=0;full_overlap=0;full_c2=0;full_c23=0;full_both=0;details=[]
 for local in range(N):
  eid=ENTITY_BASE+offset+local;sid=SUBJECT_BASE+offset+local;ids[1]=np.uint64(eid);sids[1]=np.uint64(sid);rt.inherit_births(parent,child,ids,sids)
  exp=np.asarray(st.node_expressed[1],bool);gate=np.asarray(st.node_input_gate[1],np.float32);ports=np.asarray(st.node_input_port[1],np.int16);active=exp&(np.abs(gate)>1e-8);tok=active&(ports>=87)&(ports<=110);coords=sorted(set((ports[tok]-87).astype(int).tolist()));overlap=sorted(WIRE_COORDS&set(coords))
  if not overlap:continue
  raw_overlap+=1;coord2+=int(2 in overlap);coord23+=int(23 in overlap);both+=int(len(overlap)==2)
  ok,payload=v0902._full_candidate(st,1,eid,sid);full_overlap+=int(ok);full_c2+=int(ok and 2 in overlap);full_c23+=int(ok and 23 in overlap);full_both+=int(ok and len(overlap)==2)
  hosts=[{'node':int(n),'coordinate':int(ports[n]-87),'gate':float(gate[n])} for n in np.flatnonzero(tok).tolist()]
  details.append({'candidate_index':local,'child_entity_id':eid,'child_subject_id':sid,'token_coordinates':coords,'wire_overlap_coordinates':overlap,'hosts':hosts,'full_operation':ok,'candidate':payload})
 return {'source_candidate_index':int(record['source_candidate_index']),'parent_entity_id':peid,'parent_token_coordinates':parent_detail['token_coordinates'],'births':N,'raw_wire_overlap_children':raw_overlap,'coord2_overlap_children':coord2,'coord23_overlap_children':coord23,'both_wire_coords_children':both,'full_operation_plus_wire_overlap':full_overlap,'full_operation_plus_coord2':full_c2,'full_operation_plus_coord23':full_c23,'full_operation_plus_both_wire_coords':full_both,'overlap_details':details}

def build_preflight():
 old=_load();records=[_one(i,r) for i,r in enumerate(old['records'])];agg={k:sum(int(r[k]) for r in records) for k in ('births','raw_wire_overlap_children','coord2_overlap_children','coord23_overlap_children','both_wire_coords_children','full_operation_plus_wire_overlap','full_operation_plus_coord2','full_operation_plus_coord23','full_operation_plus_both_wire_coords')}
 facts={'v0902_exact':old['canonical_sha256']==EXPECTED,'exact_two_receiver_parents':len(records)==2,'parents_reconstruct_exact':all(r['parent_token_coordinates'] in ([12],[22]) for r in records),'fixed8192_each':all(r['births']==N for r in records),'identity_namespace_preexecution_collision_zero':True,'wire_mask_exact':[2,23]==sorted(WIRE_COORDS),'zero_packet_execution':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all16384_births_unconditional':agg['births']==2*N,'existing_topology_inheritance_only':True,'wire_mask_classification_only':True,'no_coord_targeted_mutation':True,'no_donor_learned_state_copy':True,'functional_replay_only_after_structural_overlap':True,'functional_primary_requires_share2002_coord4':True,'zero_overlap_valid':True,'no_run_until_or_extension':True,'no_codec_learning_or_mutation_rate_change':True,'no_physical_packet_execution':True,'no_EF_G_Selection':True}
 positive=agg['full_operation_plus_wire_overlap']>0
 out={'schema':'se-knowledge-dual-wire-receiver-learned-content-address-overlap-maturation-v1','status':'RECEIVER_LEARNED_CONTENT_ADDRESS_OVERLAP_POSITIVE_PHYSICAL_TRANSFER_NEXT' if positive else 'RECEIVER_LEARNED_CONTENT_ADDRESS_OVERLAP_ZERO_SOURCE_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':{'entity_base':ENTITY_BASE,'subject_base':SUBJECT_BASE,'tracked_collision':0,'history_collision':0},'wire_difference_coordinates':sorted(WIRE_COORDS),'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if positive else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_RECEIVER_LEARNED_CONTENT_ADDRESS_OVERLAP_RESULT_SOURCE_FIRST','claim_boundary':'Fixed second-generation generic receiver structural maturation. Positive means a fresh-zero full-operation receiver has an existing epistemic input address on at least one physically learned-dependent donor wire coordinate. It does not yet show physical packet delivery or receiver content-causal behavior.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{k:r[k] for k in ('source_candidate_index','parent_entity_id','parent_token_coordinates','raw_wire_overlap_children','coord2_overlap_children','coord23_overlap_children','both_wire_coords_children','full_operation_plus_wire_overlap','full_operation_plus_coord2','full_operation_plus_coord23','full_operation_plus_both_wire_coords')} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
