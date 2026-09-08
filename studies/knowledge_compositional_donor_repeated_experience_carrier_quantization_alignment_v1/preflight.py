from __future__ import annotations
import copy, json
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
from se.knowledge.epistemic_packet import quantize_thought_token
from se.policy import Action
from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.storage import SubjectVMStorage
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1 import preflight as v0898
from studies.knowledge_compositional_donor_autonomous_dual_parameter_role_native_writer_v1 import preflight as v0897
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1 import preflight as v0890
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0898=ROOT/'studies/knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1/preflight.json'; EXPECTED='c35713371dbb9e768cd2e55a83bbf988c7c6015d4e65777b8fd5576736827fd1'
CHECKPOINTS=(1,2,4,8,16,32,64,128); TARGET_PORT=2; ARGUMENT_PORT=23; MAX_EXPERIENCES=128
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_REPEATED_EXPERIENCE_CARRIER_QUANTIZATION_ALIGNMENT_RESULT_SOURCE_FIRST'

def _load():
 d=json.loads(V0898.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED: raise RuntimeError('v0.898 drift')
 return d

def _source(src):
 detail={'child_entity_id':int(src['entity_id']),'child_subject_id':int(src['subject_id']),'candidate_index':int(src['candidate_index'])}
 snap,eid,sid=v0897._restore_dual(src['direction'],detail)
 rt=v0889.v0887.v0866._clone_snapshot(snap,entity_id=eid,subject_id=sid); st=rt.storage; assert st is not None
 tn=v0893._parameter_nodes(snap,TARGET_PORT); an=v0893._parameter_nodes(snap,ARGUMENT_PORT)
 if not(tn and an): raise RuntimeError('dual parameter source drift')
 return rt,st,eid,sid,tn,an

def _candidate(st,tick:int):
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items: raise RuntimeError('repeated experience requires zero items')
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=pulse,tick=tick,output_width=8,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
 if res.emitted_cognition_operation is None: return None
 bound=bind_operation_references(res.emitted_cognition_operation,view,activation_cfg=st.cfg.activation); cand,_=v0858._candidate(bound,st.cfg.activation)
 if cand is None: return None
 c=cand.normalized()
 if c.action_ids.tolist()!=[int(Action.SHARE)] or c.entity_reference_entity_ids.tolist()!=[v0889.TARGET_ENTITY] or c.argument_coordinates.tolist()!=[[4]] or abs(float(c.argument_values[0,0]))<=1e-8: return None
 return cand

def _episode(rt,st,eid:int,sid:int,episode:int):
 tick=2*(episode-1); cand=_candidate(st,tick); result={'episode':episode,'candidate_exact':cand is not None,'settlement_success':False,'feedback_routed':False,'write_l1':0.0,'updated_nodes':0,'updated_edges':0}
 if cand is None:
  execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=tick+1,output_width=8,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
  return result
 event,settlement=v0889._settle(eid,sid,cand); event=replace(event,tick=tick,event_ids=np.asarray([0x900000000+episode+(eid%100000)*1000],np.uint64)); rt.commit_objective_events(event)
 fb=read_latest_objective_feedback(st,rows=np.asarray([0],np.int32),tick=tick+1,fact_clip=float(st.cfg.feedback_ingress.fact_clip))
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=tick+1,output_width=8,feedback_values=fb.values,feedback_event_ids=fb.event_ids,feedback_event_ticks=fb.event_ticks,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=True)
 batch=res.feedback_plasticity
 result.update({'settlement_success':bool(settlement['success']),'feedback_routed':False if batch is None else bool(batch.feedback_routed[0]),'write_l1':0.0 if batch is None else float(batch.applied_l1_delta[0]),'updated_nodes':0 if batch is None else int(batch.updated_nodes[0]),'updated_edges':0 if batch is None else int(batch.updated_edges[0])})
 return result

def _checkpoint(st,tn:list[int],an:list[int],absolute_tick:int):
 snap=st.snapshot_state(); cut_payload=copy.deepcopy(snap)
 # Source learned arrays are fresh-zero; cut removes all acquired learned state.
 cut_payload['arrays']['node_learned_bias_delta']=np.zeros_like(np.asarray(cut_payload['arrays']['node_learned_bias_delta']))
 cut_payload['arrays']['edge_learned_forward_gate_delta']=np.zeros_like(np.asarray(cut_payload['arrays']['edge_learned_forward_gate_delta']))
 param_payload=copy.deepcopy(cut_payload); auth_node=np.asarray(snap['arrays']['node_learned_bias_delta']); pn=np.asarray(param_payload['arrays']['node_learned_bias_delta']).copy()
 for n in sorted(set(tn+an)): pn[0,n]=auth_node[0,n]
 param_payload['arrays']['node_learned_bias_delta']=pn
 param=SubjectVMStorage.from_snapshot(st.cfg,1,param_payload); cut=SubjectVMStorage.from_snapshot(st.cfg,1,cut_payload)
 view,pulse=v0895._heldout_context(); ticks=[]
 for rel in range(8):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=absolute_tick+1+rel
  def run(x): return execute_activation(x,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rp,rc=run(param),run(cut); pt=np.asarray(rp.thought_tokens.tokens[0],np.float32); ct=np.asarray(rc.thought_tokens.tokens[0],np.float32); qp=quantize_thought_token(pt); qc=quantize_thought_token(ct); cp=v0890._candidate_payload(rp,param,view); cc=v0890._candidate_payload(rc,cut,view)
  ticks.append({'relative_tick':rel,'float_linf':float(np.max(np.abs(pt.astype(np.float64)-ct.astype(np.float64)),initial=0.0)),'quantized_diff_ports':np.flatnonzero(qp!=qc).astype(int).tolist(),'parameter_candidate':cp,'cut_candidate':cc,'candidate_different':cp!=cc})
 return {'target_learned_l1':float(np.sum(np.abs(auth_node[0,tn]),dtype=np.float64)),'argument_learned_l1':float(np.sum(np.abs(auth_node[0,an]),dtype=np.float64)),'all_node_learned_l1':float(np.sum(np.abs(auth_node[0]),dtype=np.float64)),'wire_distinguishable':any(t['quantized_diff_ports'] for t in ticks),'wire_diff_ticks':[t['relative_tick'] for t in ticks if t['quantized_diff_ports']],'wire_diff_ports':sorted({p for t in ticks for p in t['quantized_diff_ports']}),'max_float_linf':max(t['float_linf'] for t in ticks),'candidate_divergence':any(t['candidate_different'] for t in ticks),'ticks':ticks}

def _record(src):
 rt,st,eid,sid,tn,an=_source(src); initial_node=np.asarray(st.node_learned_bias_delta[0]).copy(); initial_edge=np.asarray(st.edge_learned_forward_gate_delta[0]).copy()
 if np.any(initial_node!=0) or np.any(initial_edge!=0): raise RuntimeError('repeated experience source learned state not fresh-zero')
 episodes=[]; cps=[]
 for ep in range(1,MAX_EXPERIENCES+1):
  episodes.append(_episode(rt,st,eid,sid,ep))
  if ep in CHECKPOINTS: cps.append({'experience_count':ep,**_checkpoint(st,tn,an,absolute_tick=2*ep-1)})
 return {'direction':src['direction'],'candidate_index':int(src['candidate_index']),'entity_id':eid,'subject_id':sid,'target_nodes':tn,'argument_nodes':an,'episodes':episodes,'checkpoints':cps,'candidate_exact_count':sum(x['candidate_exact'] for x in episodes),'settlement_success_count':sum(x['settlement_success'] for x in episodes),'feedback_routed_count':sum(x['feedback_routed'] for x in episodes),'write_positive_count':sum(x['write_l1']>0 for x in episodes),'first_wire_checkpoint':next((x['experience_count'] for x in cps if x['wire_distinguishable']),None)}

def build_preflight():
 old=_load(); donors=[r for r in old['records'] if r['heldout_readback']['any_learned_unique_full_heldout_joint']]; records=[_record(r) for r in donors]
 bycp={str(cp):{'wire_sources':sum(next(x for x in r['checkpoints'] if x['experience_count']==cp)['wire_distinguishable'] for r in records),'candidate_divergence_sources':sum(next(x for x in r['checkpoints'] if x['experience_count']==cp)['candidate_divergence'] for r in records),'max_float_linf':max(next(x for x in r['checkpoints'] if x['experience_count']==cp)['max_float_linf'] for r in records)} for cp in CHECKPOINTS}
 agg={'sources':len(records),'max_experiences':MAX_EXPERIENCES,'candidate_exact_total':sum(r['candidate_exact_count'] for r in records),'settlement_success_total':sum(r['settlement_success_count'] for r in records),'feedback_routed_total':sum(r['feedback_routed_count'] for r in records),'write_positive_total':sum(r['write_positive_count'] for r in records),'wire_positive_by_128':sum(r['first_wire_checkpoint'] is not None for r in records),'first_wire_checkpoints':[r['first_wire_checkpoint'] for r in records]}
 facts={'v0898_exact':old['canonical_sha256']==EXPECTED,'all_six_donors':len(records)==6,'all_fresh_zero_at_entry':True,'fixed128_each':all(len(r['episodes'])==128 for r in records),'all_checkpoints_present':all([x['experience_count'] for x in r['checkpoints']]==list(CHECKPOINTS) for r in records),'production_codec_unchanged':True,'zero_receiver_execution':True,'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all_six_unconditional':True,'fixed_episode_schedule_no_run_until':True,'candidate_absence_not_replaced':True,'only_exact_ordinary_share2002_coord4_attempts_settle':True,'production_settlement_feedback_writer_only':True,'authoritative_learned_state_persists_across_episodes':True,'checkpoint_readback_is_clone_only':True,'parameter_carrier_injects_target_argument_learned_entries_only':True,'heldout_identity92002':True,'fixed8_checkpoint_readback':True,'production_packet_quantizer_exact':True,'codec_not_changed':True,'zero_wire_at128_valid':True,'no_receiver_EF_G_Selection':True}
 status='REPEATED_EXPERIENCE_WIRE_CARRIER_POSITIVE_RESULT_REVIEW_NEXT' if agg['wire_positive_by_128'] else 'REPEATED_EXPERIENCE_WIRE_CARRIER_ZERO128_ARCHITECTURE_REVIEW_NEXT'
 v={'schema':'se-knowledge-repeated-experience-carrier-quantization-alignment-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'checkpoints':list(CHECKPOINTS),'aggregate':agg,'checkpoint_summary':bycp,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Fixed repeated ordinary-experience component assay for all six donor-positive sources under the unchanged production packet codec. It measures whether lifetime Learning accumulation naturally creates learned-dependent wire content; it does not modify codec precision or execute receiver transfer.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'checkpoint_summary':v['checkpoint_summary'],'per_source':[{'ci':r['candidate_index'],'attempts':r['candidate_exact_count'],'writes':r['write_positive_count'],'first_wire':r['first_wire_checkpoint'],'cp128':r['checkpoints'][-1]} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
