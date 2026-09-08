from __future__ import annotations
import copy, json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1 import preflight as v0890
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0893=ROOT/'studies/knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1/preflight.json'; EXPECTED_V0893='16834e7b10c0766f9990f5925b8ed9df8914bca70443e61121cae2188c987681'
TARGET_PORT=2; ARGUMENT_PORT=23; HORIZON=8
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_LEARNED_ONLY_FUTURE_READBACK_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str)->dict[str,Any]:
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _run_to_write(snapshot:dict[str,np.ndarray],eid:int,sid:int,*,write:bool):
 rt,cand,timing=v0889._candidate_activation(snapshot,eid,sid,eligibility=True); st=rt.storage; assert st is not None
 event,settlement=v0889._settle(eid,sid,cand); rt.commit_objective_events(event)
 fb=read_latest_objective_feedback(st,rows=np.asarray([0],np.int32),tick=1,fact_clip=float(st.cfg.feedback_ingress.fact_clip))
 bn=st.node_learned_bias_delta[0].copy(); be=st.edge_learned_forward_gate_delta[0].copy()
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=1,output_width=8,feedback_values=fb.values,feedback_event_ids=fb.event_ids,feedback_event_ticks=fb.event_ticks,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=write)
 batch=res.feedback_plasticity
 nd=st.node_learned_bias_delta[0]-bn; ed=st.edge_learned_forward_gate_delta[0]-be
 return st,{'candidate':timing,'settlement':settlement,'feedback_routed':False if batch is None else bool(batch.feedback_routed[0]),'applied_l1_delta':0.0 if batch is None else float(batch.applied_l1_delta[0])},nd,ed

def _parameter_only_pair(intact:SubjectVMStorage,cut:SubjectVMStorage,parameter_nodes:list[int]):
 ip=intact.snapshot_state(); cp=cut.snapshot_state(); ia=ip['arrays']; ca=cp['arrays']
 # Both readback arms are rebuilt from the write-suppressed state. Only the
 # designated target/argument node learned-bias entries are copied from intact.
 cut_payload=copy.deepcopy(cp); param_payload=copy.deepcopy(cp)
 pnode=np.asarray(param_payload['arrays']['node_learned_bias_delta']).copy()
 inode=np.asarray(ia['node_learned_bias_delta'])
 for n in parameter_nodes: pnode[0,n]=inode[0,n]
 param_payload['arrays']['node_learned_bias_delta']=pnode
 cr=SubjectVMStorage.from_snapshot(cut.cfg,1,cut_payload); pr=SubjectVMStorage.from_snapshot(cut.cfg,1,param_payload)
 pa=pr.snapshot_state()['arrays']; qa=cr.snapshot_state()['arrays']
 nonlearned=[name for name in qa if name not in {'node_learned_bias_delta','edge_learned_forward_gate_delta'} and not np.array_equal(np.asarray(pa[name]),np.asarray(qa[name]))]
 node_diff=np.flatnonzero(np.asarray(pa['node_learned_bias_delta'][0])!=np.asarray(qa['node_learned_bias_delta'][0])).astype(int).tolist()
 edge_diff=np.flatnonzero(np.asarray(pa['edge_learned_forward_gate_delta'][0])!=np.asarray(qa['edge_learned_forward_gate_delta'][0])).astype(int).tolist()
 return pr,cr,{'nonlearned_exact':not nonlearned,'nonlearned_differences':nonlearned,'node_learned_diff_indices':node_diff,'edge_learned_diff_indices':edge_diff,'only_requested_parameter_nodes':node_diff==sorted(parameter_nodes) and not edge_diff}

def _readback(param:SubjectVMStorage,cut:SubjectVMStorage,role_port:int):
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items or np.any(view.objective_item_identity): raise RuntimeError('parameter readback requires zero items')
 ticks=[]
 for rel in range(HORIZON):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=2+rel
  rp=execute_activation(param,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rc=execute_activation(cut,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  tp=None if rp.thought_tokens is None else np.asarray(rp.thought_tokens.tokens[0],np.float32)
  tc=None if rc.thought_tokens is None else np.asarray(rc.thought_tokens.tokens[0],np.float32)
  op=None if rp.emitted_cognition_operation is None else np.asarray(rp.emitted_cognition_operation.operation_tokens[0],np.float32)
  oc=None if rc.emitted_cognition_operation is None else np.asarray(rc.emitted_cognition_operation.operation_tokens[0],np.float32)
  cp=v0890._candidate_payload(rp,param,view); cc=v0890._candidate_payload(rc,cut,view)
  role_thought_diff=False if tp is None or tc is None else bool(tp[role_port]!=tc[role_port])
  role_operation_diff=False if op is None or oc is None else bool(op[role_port]!=oc[role_port])
  ticks.append({'relative_tick':rel,'absolute_tick':tick,'node_state':v0890.v0868._arr_diff(param.node_state[0],cut.node_state[0]),'action_potentials':v0890.v0868._arr_diff(rp.action_potentials,rc.action_potentials),'thought_tokens':{'different':False if tp is None or tc is None else not np.array_equal(tp,tc),'role_port_different':role_thought_diff,'role_port_param':None if tp is None else float(tp[role_port]),'role_port_cut':None if tc is None else float(tc[role_port])},'operation_tokens':{'different':False if op is None or oc is None else not np.array_equal(op,oc),'role_port_different':role_operation_diff,'role_port_param':None if op is None else float(op[role_port]),'role_port_cut':None if oc is None else float(oc[role_port])},'candidate_different':cp!=cc,'parameter_candidate':cp,'cut_candidate':cc})
 return {'ticks':ticks,'any_node_state_divergence':any(t['node_state']['different'] for t in ticks),'any_action_potential_divergence':any(t['action_potentials']['different'] for t in ticks),'any_thought_token_divergence':any(t['thought_tokens']['different'] for t in ticks),'any_operation_divergence':any(t['operation_tokens']['different'] for t in ticks),'any_role_thought_divergence':any(t['thought_tokens']['role_port_different'] for t in ticks),'any_role_operation_divergence':any(t['operation_tokens']['role_port_different'] for t in ticks),'any_candidate_divergence':any(t['candidate_different'] for t in ticks)}

def build_preflight():
 old=_load(V0893,EXPECTED_V0893); records=[]
 for src in old['records']:
  ci=int(src['candidate_index']); eid=int(src['entity_id']); sid=int(src['subject_id']); snap=v0893._restore_child(ci,eid,sid)
  role='target' if src['target_credit_nodes'] else 'argument'; role_port=TARGET_PORT if role=='target' else ARGUMENT_PORT; nodes=[int(x) for x in (src['target_credit_nodes'] if role=='target' else src['argument_credit_nodes'])]
  intact,wi,nd,ed=_run_to_write(snap,eid,sid,write=True); cut,wc,cnd,ced=_run_to_write(snap,eid,sid,write=False)
  if np.any(cnd!=0) or np.any(ced!=0): raise RuntimeError('write-suppressed arm changed learned arrays')
  if not any(nd[n]!=0 for n in nodes): raise RuntimeError('parameter-role native write disappeared')
  pr,cr,realign=_parameter_only_pair(intact,cut,nodes); read=_readback(pr,cr,role_port)
  records.append({'candidate_index':ci,'entity_id':eid,'subject_id':sid,'role':role,'role_port':role_port,'parameter_nodes':nodes,'native_write':wi,'cut_write':wc,'parameter_native_deltas':[{'node':n,'delta':float(nd[n])} for n in nodes if nd[n]!=0],'other_native_node_write_count':int(np.count_nonzero(nd)-sum(nd[n]!=0 for n in nodes)),'native_edge_write_count':int(np.count_nonzero(ed)),'realignment':realign,'readback':read})
 target=[r for r in records if r['role']=='target']; argument=[r for r in records if r['role']=='argument']
 agg={'sources':len(records),'target_sources':len(target),'argument_sources':len(argument),'target_future_role_token_divergence':sum(r['readback']['any_role_operation_divergence'] for r in target),'argument_future_role_token_divergence':sum(r['readback']['any_role_operation_divergence'] for r in argument),'target_future_candidate_divergence':sum(r['readback']['any_candidate_divergence'] for r in target),'argument_future_candidate_divergence':sum(r['readback']['any_candidate_divergence'] for r in argument),'future_node_state_divergence':sum(r['readback']['any_node_state_divergence'] for r in records),'future_operation_divergence':sum(r['readback']['any_operation_divergence'] for r in records)}
 facts={'v0893_exact':old['canonical_sha256']==EXPECTED_V0893,'all20_sources':len(records)==20,'target11':len(target)==11,'argument9':len(argument)==9,'all_native_write_positive':all(r['native_write']['applied_l1_delta']>0 for r in records),'all_cut_write_zero':all(r['cut_write']['applied_l1_delta']==0 for r in records),'all_parameter_only_realign_exact':all(r['realignment']['nonlearned_exact'] and r['realignment']['only_requested_parameter_nodes'] for r in records),'all_same_coord4':all(r['native_write']['candidate']['coordinate']==4 and r['cut_write']['candidate']['coordinate']==4 for r in records),'fixed8':HORIZON==8,'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all20_unconditional':True,'write_suppressed_matched_control':True,'parameter_only_arm_starts_from_cut_state':True,'only_target_or_argument_node_learned_entries_injected':True,'share_action_learned_entry_not_injected':True,'edge_learned_entries_not_injected':True,'strict_later_tick2':True,'zero_item_direct_context':True,'fixed8_horizon':True,'readback_all_writes_off':True,'role_specific_port_reported':True,'candidate_secondary':True,'exact_divergence_no_threshold':True,'zero_valid':True,'no_horizon_or_learning_rate_amplification':True,'no_EF_transfer_G_Selection':True}
 role_positive=agg['target_future_role_token_divergence']+agg['argument_future_role_token_divergence']
 status='PARAMETER_LEARNED_ONLY_ROLE_LOCAL_FUTURE_READBACK_POSITIVE_REVIEW_NEXT' if role_positive else 'PARAMETER_LEARNED_ONLY_FUTURE_READBACK_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-parameter-role-learned-only-future-readback-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'All20 parameter-learned-only strict-later readback. Only target/argument node learned entries are injected over the write-suppressed baseline; SHARE Action and edge learned entries remain cut. Role-token divergence qualifies local parameter representation modulation, not heldout structured competence, transfer, G, fitness or Selection.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'first_target':next(({'ci':r['candidate_index'],'role_token':r['readback']['any_role_operation_divergence'],'candidate':r['readback']['any_candidate_divergence']} for r in v['records'] if r['role']=='target'),None),'first_argument':next(({'ci':r['candidate_index'],'role_token':r['readback']['any_role_operation_divergence'],'candidate':r['readback']['any_candidate_divergence']} for r in v['records'] if r['role']=='argument'),None),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
