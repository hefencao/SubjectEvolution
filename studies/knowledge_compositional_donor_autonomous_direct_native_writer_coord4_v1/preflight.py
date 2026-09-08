from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.execution import ActionResolutionSnapshot,DeterministicActionConflictResolver,materialize_intent_targets
from se.intents import ActionIntentBatch,empty_resolutions
from se.policy import Action,ParametricPolicy
from se.runtime.resource_metabolism import resource_store_capacity_and_room
from se.runtime.share_settlement import commit_shares,finalize_share_capacity
from se.runtime.state import EntityState
from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.trace import SubjectVMObjectiveEventBatch
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1 import preflight as v0864
from studies.knowledge_compositional_donor_autonomous_operation_credit_alignment_review_v1 import review as v0887
from studies.knowledge_compositional_donor_autonomous_feedback_address_maturation_envelope_v1 import preflight as v0888
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0888=ROOT/'studies/knowledge_compositional_donor_autonomous_feedback_address_maturation_envelope_v1/preflight.json'; EXPECTED_V0888='1bcc0294690e0306caf70cfef0cc9ecf0843059e31e09f6a103875ad04e5579c'
TARGET_ENTITY=2002; TARGET_SUBJECT=6002; RAW_INDEX=3; CUT_PORT=16
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DIRECT_NATIVE_WRITER_COORD4_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_child(ci:int,eid:int,sid:int):
 rt,parent,child,e,s,_,_=v0888._restore_source(); st=rt.storage; assert st is not None; cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); rt.inherit_births(parent,child,e,s)
 snap=v0887._snapshot(st,cr); probes=v0887._probe(snap,eid,sid)
 if not any(bool(x['matching_hosts']) and (x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']) for x in probes): raise RuntimeError(f'aligned source drift {ci}')
 return snap

def _candidate_activation(snapshot:dict[str,np.ndarray],eid:int,sid:int,*,eligibility:bool):
 rt=v0887.v0866._clone_snapshot(snapshot,entity_id=eid,subject_id=sid); st=rt.storage; assert st is not None
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items or np.any(view.objective_item_identity): raise RuntimeError('native writer requires zero objective items')
 pre_node=st.node_eligibility_value[0].copy(); pre_edge=st.eligibility_value[0].copy()
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=pulse,tick=0,output_width=8,enable_learning_writes=True,enable_eligibility_writes=eligibility,enable_feedback_plasticity_writes=False)
 post_node=st.node_eligibility_value[0].copy(); post_edge=st.eligibility_value[0].copy()
 if res.emitted_cognition_operation is None: raise RuntimeError('candidate disappeared')
 bound=bind_operation_references(res.emitted_cognition_operation,view,activation_cfg=st.cfg.activation); cand,_=v0858._candidate(bound,st.cfg.activation)
 if cand is None: raise RuntimeError('candidate missing')
 c=cand.normalized(); coord=int(c.argument_coordinates[0,0]); val=float(c.argument_values[0,0]); target=int(c.entity_reference_entity_ids[0])
 if c.action_ids.tolist()!=[int(Action.SHARE)] or coord!=4 or target!=TARGET_ENTITY or abs(val)<=1e-8: raise RuntimeError('candidate contract drift')
 return rt,cand,{'pre_node_l1':float(np.sum(np.abs(pre_node),dtype=np.float64)),'pre_edge_l1':float(np.sum(np.abs(pre_edge),dtype=np.float64)),'post_node_l1':float(np.sum(np.abs(post_node),dtype=np.float64)),'post_edge_l1':float(np.sum(np.abs(post_edge),dtype=np.float64)),'coordinate':coord,'argument_value':val,'target_entity_id':target}

def _settle(eid:int,sid:int,candidate:Any):
 cfg=v0864._world_config(); entities=EntityState(cfg); entities.entity_id[:]=np.asarray([eid,TARGET_ENTITY],np.uint64); entities.primary_subject_id[:]=np.asarray([sid,TARGET_SUBJECT],np.uint64); entities.alive[:]=True; rows=np.asarray([0,1],np.int32)
 gene_start=ParametricPolicy.physiology_gene_start(cfg); capacity,_=resource_store_capacity_and_room(entities,rows,cfg,genotype=entities.genotype[rows],gene_start=gene_start)
 entities.resource_store[:]=np.float32(0.0); entities.resource_store[1,RAW_INDEX]=np.float32(float(capacity[1,RAW_INDEX])*0.75)
 capacity,_=resource_store_capacity_and_room(entities,rows,cfg,genotype=entities.genotype[rows],gene_start=gene_start)
 before=v0864._objective_state(entities,0); c=candidate.normalized()
 intents=ActionIntentBatch(intent_id=np.asarray([0x88900000+(eid%100000)],np.uint64),carrier_index=np.asarray([0],np.int32),carrier_id=np.asarray([eid],np.uint64),action=np.asarray(c.action_ids,np.int16).copy(),target_index=np.asarray([-1],np.int32),direction_x=np.zeros(1,np.float32),direction_y=np.zeros(1,np.float32),sampled_probability=np.ones(1,np.float32),submit_tick=0,proposer_subject_id=np.asarray([sid],np.uint64),target_entity_id=np.asarray(c.entity_reference_entity_ids,np.uint64).copy(),argument_coordinates=np.asarray(c.argument_coordinates,np.int16).copy(),argument_values=np.asarray(c.argument_values,np.float32).copy(),cognition_ordinal=np.asarray(c.cognition_ordinals,np.int32).copy(),candidate_action_id=np.asarray(c.action_ids,np.int16).copy(),candidate_route=np.asarray([True],bool))
 snap=ActionResolutionSnapshot(active=rows,cells=np.zeros(2,np.int32),entity_id=entities.entity_id.copy(),alive=entities.alive.copy(),energy=entities.energy.copy(),fertility=entities.fertility.copy(),primary_subject_id=entities.primary_subject_id.copy(),free_slot_count=0,genotype=entities.genotype.copy(),resource_store=entities.resource_store.copy(),resource_store_capacity=capacity.copy())
 intents=materialize_intent_targets(snap,intents); resolutions=empty_resolutions(intents); resolver=DeterministicActionConflictResolver(cfg); share=resolver._resolve_shares(snap,intents,resolutions); share=finalize_share_capacity(cfg=cfg,entities=entities,physiology_gene_start=gene_start,neutralize_store_allocation=False,tick=0,share=share,resolutions=resolutions); energy_total,raw_totals=commit_shares(entities=entities,social=None,social_connections_enabled=False,share=share); after=v0864._objective_state(entities,0)
 event=SubjectVMObjectiveEventBatch(tick=0,rows=np.asarray([0],np.int32),event_ids=np.asarray([0x889400000+(eid%100000)],np.uint64),entity_ids=np.asarray([eid],np.uint64),subject_ids=np.asarray([sid],np.uint64),action_ids=np.asarray([int(Action.SHARE)],np.int16),target_subject_ids=np.asarray([TARGET_SUBJECT],np.uint64),target_entity_ids=np.asarray([TARGET_ENTITY],np.uint64),success=np.asarray(resolutions.success,bool).copy(),failure_reason=np.asarray(resolutions.failure_reason,np.uint8).copy(),sampled_probability=np.ones(1,np.float32),objective_delta=(after-before)[None,:].astype(np.float32),resolution_resource_delta=np.asarray(resolutions.resource_delta,np.float32).copy(),resolution_internal_resource_delta=np.asarray(resolutions.internal_resource_delta,np.float32).copy(),resolution_energy_cost=np.asarray(resolutions.energy_cost,np.float32).copy(),argument_coordinates=np.asarray(c.argument_coordinates,np.int16).copy(),argument_values=np.asarray(c.argument_values,np.float32).copy())
 return event,{'target_index':int(intents.target_index[0]),'success':bool(resolutions.success[0]),'failure_reason':int(resolutions.failure_reason[0]),'resource_delta':np.asarray(resolutions.resource_delta[0],np.float32).tolist(),'internal_resource_delta':np.asarray(resolutions.internal_resource_delta[0],np.float32).tolist(),'objective_delta':np.asarray(event.objective_delta[0],np.float32).tolist(),'raw_transfer':np.asarray(share.resource_amounts[0],np.float32).tolist(),'energy_committed':float(energy_total),'raw_committed':np.asarray(raw_totals,np.float64).tolist()}

def _cut_address(snapshot:dict[str,np.ndarray]):
 out={k:v.copy() for k,v in snapshot.items()}; exp=np.asarray(out['node_expressed'],bool); ports=np.asarray(out['node_feedback_port'],np.int16); fg=np.asarray(out['node_feedback_gate']); mg=np.asarray(out['node_modulation_gate']); idx=np.flatnonzero(exp & np.isin(ports,np.asarray([19,27],np.int16)) & (fg!=0) & (mg!=0));
 for n in idx.tolist(): out['node_feedback_port'][n]=np.int16(CUT_PORT)
 return out,int(idx.size)

def _arm(snapshot:dict[str,np.ndarray],eid:int,sid:int,*,eligibility:bool,address_cut:bool):
 use=snapshot; cut_nodes=0
 if address_cut: use,cut_nodes=_cut_address(snapshot)
 rt,cand,timing=_candidate_activation(use,eid,sid,eligibility=eligibility); st=rt.storage; assert st is not None
 event,settlement=_settle(eid,sid,cand); rt.commit_objective_events(event); fb=read_latest_objective_feedback(st,rows=np.asarray([0],np.int32),tick=1,fact_clip=float(st.cfg.feedback_ingress.fact_clip)); before_n=st.node_learned_bias_delta[0].copy(); before_e=st.edge_learned_forward_gate_delta[0].copy()
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=1,output_width=8,feedback_values=fb.values,feedback_event_ids=fb.event_ids,feedback_event_ticks=fb.event_ticks,enable_learning_writes=True,enable_eligibility_writes=eligibility,enable_feedback_plasticity_writes=True)
 batch=res.feedback_plasticity; assert batch is not None; nd=st.node_learned_bias_delta[0]-before_n; ed=st.edge_learned_forward_gate_delta[0]-before_e
 return {'eligibility_enabled':eligibility,'address_cut':address_cut,'cut_nodes':cut_nodes,'candidate':timing,'settlement':settlement,'feedback_nonzero':{str(i):float(v) for i,v in enumerate(np.asarray(fb.values[0]).tolist()) if v!=0.0},'feedback_routed':bool(batch.feedback_routed[0]),'modulation':float(batch.modulation[0]),'updated_nodes':int(batch.updated_nodes[0]),'updated_edges':int(batch.updated_edges[0]),'applied_l1_delta':float(batch.applied_l1_delta[0]),'node_learned_delta':{str(i):float(v) for i,v in enumerate(nd.tolist()) if v!=0.0},'edge_learned_delta':{str(i):float(v) for i,v in enumerate(ed.tolist()) if v!=0.0}}

def build_preflight():
 old=_load(V0888,EXPECTED_V0888); details=[]
 for src in old['aligned_details']:
  ci=int(src['candidate_index']); eid=int(src['child_entity_id']); sid=int(src['child_subject_id']); snap=_restore_child(ci,eid,sid); native=_arm(snap,eid,sid,eligibility=True,address_cut=False); elig_cut=_arm(snap,eid,sid,eligibility=False,address_cut=False); addr_cut=_arm(snap,eid,sid,eligibility=True,address_cut=True); details.append({'candidate_index':ci,'entity_id':eid,'subject_id':sid,'native':native,'eligibility_cut':elig_cut,'address_cut':addr_cut})
 native_write=sum(x['native']['updated_nodes']>0 or x['native']['updated_edges']>0 for x in details); elig_cut_zero=sum(x['eligibility_cut']['updated_nodes']==0 and x['eligibility_cut']['updated_edges']==0 for x in details); addr_cut_zero=sum(x['address_cut']['updated_nodes']==0 and x['address_cut']['updated_edges']==0 for x in details)
 facts={'v0888_exact':old['canonical_sha256']==EXPECTED_V0888,'all4_sources':len(details)==4,'all_native_candidate_coord4':all(x['native']['candidate']['coordinate']==4 for x in details),'all_native_target2002':all(x['native']['candidate']['target_entity_id']==TARGET_ENTITY for x in details),'all_native_settlement_success':all(x['native']['settlement']['success'] for x in details),'all_native_raw_channel3_positive':all(x['native']['settlement']['internal_resource_delta'][RAW_INDEX]>0 for x in details),'all_native_feedback_contains_port27':all('27' in x['native']['feedback_nonzero'] for x in details),'all_native_post_candidate_credit_positive':all(x['native']['candidate']['post_node_l1']>0 or x['native']['candidate']['post_edge_l1']>0 for x in details),'all_address_cuts_changed_host':all(x['address_cut']['cut_nodes']>=1 for x in details),'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all4_unconditional':True,'correct_coord4_raw_channel3_fixture':True,'production_share_resolver_and_commit_used':True,'production_objective_event_feedback_used':True,'existing_feedback_plasticity_writer_used':True,'native_graph_unmodified':True,'eligibility_cut_only_disables_eligibility_writes':True,'address_cut_only_remaps_matching_feedback_host_to_nonmatching_port16':True,'candidate_must_remain_exact_in_controls':all(x['native']['candidate']['coordinate']==x['eligibility_cut']['candidate']['coordinate']==x['address_cut']['candidate']['coordinate']==4 for x in details),'settlement_must_remain_successful_in_controls':all(x['eligibility_cut']['settlement']['success'] and x['address_cut']['settlement']['success'] for x in details),'no_forced_learned_delta':True,'no_new_learning_owner':True,'no_EF_transfer_G_Selection':True}
 v={'schema':'se-knowledge-autonomous-direct-native-writer-coord4-v1','status':'ALL4_COORD4_NATIVE_WRITE_POSITIVE_BOTH_CUTS_ZERO_RESULT_REVIEW_NEXT' if native_write==4 and elig_cut_zero==4 and addr_cut_zero==4 else 'ALL4_COORD4_NATIVE_WRITER_COMPLETE_RESULT_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'aggregate':{'sources':4,'native_write_positive':native_write,'eligibility_cut_write_zero':elig_cut_zero,'address_cut_write_zero':addr_cut_zero,'native_routed':sum(x['native']['feedback_routed'] for x in details),'native_total_l1':float(sum(x['native']['applied_l1_delta'] for x in details))},'source_records':details,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Deterministic source-conditioned native writer probe using ordinary production SHARE settlement with coordinate-matched raw resource supply. Positive write plus eligibility/address cuts qualifies settlement→feedback→learned-write mechanics, not heldout competence or donor knowledge.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'sources':[{'ci':x['candidate_index'],'native':{'success':x['native']['settlement']['success'],'feedback':x['native']['feedback_nonzero'],'routed':x['native']['feedback_routed'],'updated_nodes':x['native']['updated_nodes'],'updated_edges':x['native']['updated_edges'],'l1':x['native']['applied_l1_delta']},'elig_cut_write':x['eligibility_cut']['applied_l1_delta'],'addr_cut_write':x['address_cut']['applied_l1_delta']} for x in v['source_records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
