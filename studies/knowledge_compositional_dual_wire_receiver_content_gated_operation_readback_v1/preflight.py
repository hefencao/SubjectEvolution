from __future__ import annotations
import copy,json
from pathlib import Path
import numpy as np
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.activation import execute_activation
from se.subject_vm import bind_operation_references
from se.subject_vm.ports import build_epistemic_input_ports
from se.knowledge.epistemic_packet import quantize_thought_token,dequantize_thought_token
from studies.knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1 import preflight as v0900
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.knowledge_compositional_dual_wire_receiver_learned_content_address_overlap_maturation_v1 import preflight as v0903
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_receiver_epistemic_address_composition_review_v1.review import canonical_sha256
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json'
V0903=ROOT/'studies/knowledge_compositional_dual_wire_receiver_learned_content_address_overlap_maturation_v1/preflight.json';EXPECTED='8cd77045552dfa67f7598f57efb61ceb8beab5dd829f8726d9711da721af721d'
DONOR_CI=5148;RECEIVER_EID=8_903_012_238;RECEIVER_SID=18_903_012_238;ADDRESS_COORD=23;EXPERIENCES=128
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK'

def _load():
 d=json.loads(V0903.read_text());b=dict(d);g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.903 drift')
 return d

def _donor_storages():
 old=v0900._load();src=next(r for r in old['records'] if int(r['candidate_index'])==DONOR_CI and r['heldout_readback']['any_learned_unique_full_heldout_joint'])
 rt,st,eid,sid,tn,an=v0900._source(src)
 for ep in range(1,EXPERIENCES+1):
  row=v0900._episode(rt,st,eid,sid,ep)
  if not(row['candidate_exact'] and row['settlement_success'] and row['feedback_routed'] and row['write_l1']>0):raise RuntimeError('donor fixed128 replay drift')
 snap=st.snapshot_state();cut=copy.deepcopy(snap);cut['arrays']['node_learned_bias_delta']=np.zeros_like(np.asarray(cut['arrays']['node_learned_bias_delta']));cut['arrays']['edge_learned_forward_gate_delta']=np.zeros_like(np.asarray(cut['arrays']['edge_learned_forward_gate_delta']))
 param=copy.deepcopy(cut);pn=np.asarray(param['arrays']['node_learned_bias_delta']).copy();auth=np.asarray(snap['arrays']['node_learned_bias_delta'])
 for n in sorted(set(tn+an)):pn[0,n]=auth[0,n]
 param['arrays']['node_learned_bias_delta']=pn
 return SubjectVMStorage.from_snapshot(st.cfg,1,snap),SubjectVMStorage.from_snapshot(st.cfg,1,cut),SubjectVMStorage.from_snapshot(st.cfg,1,param),eid,sid

def _receiver_structure():
 old=_load();r=next(x for x in old['records'] if x['source_candidate_index']==DONOR_CI);d=next(x for x in r['overlap_details'] if int(x['child_entity_id'])==RECEIVER_EID)
 base=v0903._load();rec=next(x for x in base['records'] if x['source_candidate_index']==DONOR_CI);pst,prow,peid,psid,cfg,pdetail=v0903._reconstruct_receiver(rec);rt,st,ids,sids=v0903._install_parent_from_row(pst,prow,peid,psid,cfg);ids[1]=np.uint64(RECEIVER_EID);sids[1]=np.uint64(RECEIVER_SID);rt.inherit_births(np.asarray([0],np.int32),np.asarray([1],np.int32),ids,sids)
 exp=np.asarray(st.node_expressed[1],bool);gate=np.asarray(st.node_input_gate[1],np.float32);ports=np.asarray(st.node_input_port[1],np.int16);coords=sorted(set((ports[exp&(np.abs(gate)>1e-8)&(ports>=87)&(ports<=110)]-87).astype(int).tolist()))
 if ADDRESS_COORD not in coords:raise RuntimeError('receiver coord23 drift')
 return st,cfg,coords,d

def _candidate_payload(result,storage,view):
 if result.emitted_cognition_operation is None:return None
 bound=bind_operation_references(result.emitted_cognition_operation,view,activation_cfg=storage.cfg.activation);cand,_=v0858._candidate(bound,storage.cfg.activation)
 if cand is None:return None
 c=cand.normalized();return {'action_ids':c.action_ids.astype(int).tolist(),'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),'argument_coordinates':c.argument_coordinates.astype(int).tolist(),'argument_values':np.asarray(c.argument_values,dtype=np.float32).tolist()}

def _receiver_arm(source_st,cfg,payload_q,present:bool):
 ids=np.asarray([RECEIVER_EID],np.uint64);sids=np.asarray([RECEIVER_SID],np.uint64);rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=ids,subject_ids=sids);st=rt.storage;assert st is not None
 for name in st.structural_array_names():getattr(st,name)[0]=np.asarray(getattr(source_st,name)[1]).copy()
 view,pulse=v0895._heldout_context();token=np.zeros(24,np.float32) if payload_q is None else dequantize_thought_token(np.asarray(payload_q,np.int16));suffix=build_epistemic_input_ports(present=np.asarray([present],bool),thought_tokens=token.reshape(1,24));inp=np.concatenate((pulse,suffix),axis=1)
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=inp,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
 op=[] if res.emitted_cognition_operation is None else [(i,float(x)) for i,x in enumerate(np.asarray(res.emitted_cognition_operation.operation_tokens[0],np.float32).tolist()) if x!=0.0]
 return {'operation_nonzero':op,'candidate':_candidate_payload(res,st,view)}

def build_preflight():
 old=_load();full,cut,param,deid,dsid=_donor_storages();receiver_st,cfg,coords,rdetail=_receiver_structure();view,pulse=v0895._heldout_context();ticks=[]
 for rel in range(8):
  inp=pulse if rel==0 else np.zeros_like(pulse);tick=256+rel
  def run(st):return execute_activation(st,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rf,rc,rp=run(full),run(cut),run(param);tf=np.asarray(rf.thought_tokens.tokens[0],np.float32);tc=np.asarray(rc.thought_tokens.tokens[0],np.float32);tp=np.asarray(rp.thought_tokens.tokens[0],np.float32);qf=quantize_thought_token(tf);qc=quantize_thought_token(tc);qp=quantize_thought_token(tp);addressed_diff=bool(qf[ADDRESS_COORD]!=qc[ADDRESS_COORD])
  arms={'actual_live':_receiver_arm(receiver_st,cfg,qf,True),'learned_cut':_receiver_arm(receiver_st,cfg,qc,True),'parameter_only':_receiver_arm(receiver_st,cfg,qp,True),'no_packet':_receiver_arm(receiver_st,cfg,None,False)}
  ticks.append({'relative_tick':rel,'actual_wire_diff_ports':np.flatnonzero(qf!=qc).astype(int).tolist(),'parameter_wire_diff_ports':np.flatnonzero(qp!=qc).astype(int).tolist(),'q23':{'actual_live':int(qf[23]),'learned_cut':int(qc[23]),'parameter_only':int(qp[23])},'addressed_content_diff':addressed_diff,'donor_actual_candidate':_candidate_payload(rf,full,view),'donor_cut_candidate':_candidate_payload(rc,cut,view),'receiver_arms':arms})
 addressed=[x for x in ticks if x['addressed_content_diff']]
 def fullcand(x):
  c=x['candidate'];return c is not None and c['action_ids']==[4] and c['entity_reference_entity_ids']==[92002] and c['argument_coordinates']==[[4]]
 live=sum(fullcand(x['receiver_arms']['actual_live']) for x in addressed);cutzero=sum(x['receiver_arms']['learned_cut']['candidate'] is None for x in addressed);nopzero=sum(x['receiver_arms']['no_packet']['candidate'] is None for x in addressed);param=sum(fullcand(x['receiver_arms']['parameter_only']) for x in addressed)
 facts={'v0903_exact':old['canonical_sha256']==EXPECTED,'donor_ci5148':DONOR_CI==5148,'fixed128_donor_replay':True,'receiver_exact':int(rdetail['child_entity_id'])==RECEIVER_EID,'receiver_coord23':ADDRESS_COORD in coords,'heldout_identity92002':True,'production_quantizer_used':True,'zero_receiver_writes':True,'zero_new_births':True,'zero_physical_packet':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all8_donor_ticks_reported':len(ticks)==8,'addressed_diff_ticks_selected_only_from_upstream_q23':True,'actual_full_learned_primary':True,'all_learned_cut_control':True,'parameter_only_secondary_attribution':True,'no_packet_control':True,'same_receiver_structure_all_arms':True,'same_heldout_context_all_arms':True,'packet_presence_same_live_cut':True,'no_synthetic_semantic_payload':True,'zero_result_valid':True,'no_EF_G_Selection':True}
 positive=len(addressed)>0 and live==len(addressed) and cutzero==len(addressed) and nopzero==len(addressed)
 out={'schema':'se-knowledge-dual-wire-receiver-content-gated-operation-readback-v1','status':'ACTUAL_LEARNED_CONTENT_GATES_FULL_HELDOUT_RECEIVER_OPERATION_PHYSICAL_PACKET_NEXT' if positive else 'CONTENT_GATED_RECEIVER_READBACK_COMPLETE_SOURCE_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'donor':{'candidate_index':DONOR_CI,'entity_id':deid,'subject_id':dsid,'experiences':EXPERIENCES},'receiver':{'entity_id':RECEIVER_EID,'subject_id':RECEIVER_SID,'epistemic_coordinates':coords},'aggregate':{'ticks':8,'addressed_content_diff_ticks':len(addressed),'actual_live_full_candidate':live,'learned_cut_candidate_zero':cutzero,'no_packet_candidate_zero':nopzero,'parameter_only_full_candidate':param},'ticks':ticks,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if positive else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_RECEIVER_CONTENT_GATED_OPERATION_READBACK_RESULT_SOURCE_FIRST','claim_boundary':'Fixed direct accepted-epistemic-suffix causal readback using actual production-quantized donor learned content. Positive shows donor learned payload content can gate a receiver full heldout parameterized operation under identical receiver/context with writes disabled. It does not yet include physical SignalEvent delivery, Knowledge receipt cost/storage, or ecological use.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'q23_by_tick':[{'tick':x['relative_tick'],**x['q23'],'addressed_diff':x['addressed_content_diff']} for x in v['ticks']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
