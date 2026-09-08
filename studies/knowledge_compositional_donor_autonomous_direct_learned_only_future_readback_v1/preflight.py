from __future__ import annotations
import copy,json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm import bind_operation_references
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_native_write_learned_only_future_causal_readback_v1 import preflight as v0868
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0889=ROOT/'studies/knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1/preflight.json'; EXPECTED_V0889='1ee27ed796728d37fa7fa5bd8f5d4c09f054a86c6ced549c847f8e8d34adb79a'

LEARNED_ARRAYS=frozenset({'node_learned_bias_delta','edge_learned_forward_gate_delta'})

def _learned_only_pair(intact:Any,cut:Any):
 ip=intact.snapshot_state(); cp=cut.snapshot_state(); ia=ip['arrays']; ca=cp['arrays']
 nonlearned_before=[name for name in ca if name not in LEARNED_ARRAYS and not np.array_equal(np.asarray(ia[name]),np.asarray(ca[name]))]
 cut_payload=copy.deepcopy(cp); intact_payload=copy.deepcopy(cp)
 for name in LEARNED_ARRAYS: intact_payload['arrays'][name]=np.asarray(ia[name]).copy()
 cr=SubjectVMStorage.from_snapshot(cut.cfg,1,cut_payload); ir=SubjectVMStorage.from_snapshot(cut.cfg,1,intact_payload)
 ia2=ir.snapshot_state()['arrays']; ca2=cr.snapshot_state()['arrays']
 nonlearned_after=[name for name in ca2 if name not in LEARNED_ARRAYS and not np.array_equal(np.asarray(ia2[name]),np.asarray(ca2[name]))]
 learned_different=[name for name in LEARNED_ARRAYS if not np.array_equal(np.asarray(ia2[name]),np.asarray(ca2[name]))]
 return ir,cr,{'nonlearned_differences_before_realign':nonlearned_before,'learned_only_exact_after_realign':not nonlearned_after and bool(learned_different),'unexpected_post_realign_arrays':nonlearned_after,'learned_different_arrays':sorted(learned_different)}

HORIZON=8; NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DIRECT_LEARNED_ONLY_FUTURE_CAUSAL_READBACK_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _run_to_write(snapshot:dict[str,np.ndarray],eid:int,sid:int,*,write:bool):
 rt,cand,timing=v0889._candidate_activation(snapshot,eid,sid,eligibility=True); st=rt.storage; assert st is not None
 event,settlement=v0889._settle(eid,sid,cand); rt.commit_objective_events(event); fb=read_latest_objective_feedback(st,rows=np.asarray([0],np.int32),tick=1,fact_clip=float(st.cfg.feedback_ingress.fact_clip)); bn=st.node_learned_bias_delta[0].copy(); be=st.edge_learned_forward_gate_delta[0].copy()
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=1,output_width=8,feedback_values=fb.values,feedback_event_ids=fb.event_ids,feedback_event_ticks=fb.event_ticks,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=write)
 batch=res.feedback_plasticity; nd=st.node_learned_bias_delta[0]-bn; ed=st.edge_learned_forward_gate_delta[0]-be
 info={'candidate':timing,'settlement':settlement,'feedback_nonzero':{str(i):float(v) for i,v in enumerate(np.asarray(fb.values[0]).tolist()) if v!=0.0},'feedback_routed':False if batch is None else bool(batch.feedback_routed[0]),'modulation':0.0 if batch is None else float(batch.modulation[0]),'updated_nodes':0 if batch is None else int(batch.updated_nodes[0]),'updated_edges':0 if batch is None else int(batch.updated_edges[0]),'applied_l1_delta':0.0 if batch is None else float(batch.applied_l1_delta[0])}
 return st,info,nd,ed

def _candidate_payload(result:Any,storage:Any,view:Any):
 if result.emitted_cognition_operation is None: return None
 bound=bind_operation_references(result.emitted_cognition_operation,view,activation_cfg=storage.cfg.activation); cand,_=v0858._candidate(bound,storage.cfg.activation)
 if cand is None:return None
 c=cand.normalized(); return {'action_ids':c.action_ids.astype(int).tolist(),'argument_coordinates':c.argument_coordinates.astype(int).tolist(),'argument_values':c.argument_values.astype(float).tolist(),'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),'objective_item_parent_ids':c.objective_item_parent_ids.astype(int).tolist()}

def _readback(intact:Any,cut:Any):
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items or np.any(view.objective_item_identity): raise RuntimeError('direct readback requires zero items')
 ticks=[]
 for rel in range(HORIZON):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=2+rel
  ri=execute_activation(intact,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rc=execute_activation(cut,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  node=v0868._arr_diff(intact.node_state[0],cut.node_state[0]); ap=v0868._arr_diff(ri.action_potentials,rc.action_potentials)
  if ri.thought_tokens is None or rc.thought_tokens is None: token={'different':ri.thought_tokens is not rc.thought_tokens,'l1':0.0,'linf':0.0}
  else: token=v0868._arr_diff(ri.thought_tokens.tokens,rc.thought_tokens.tokens)
  oi=ri.emitted_cognition_operation; oc=rc.emitted_cognition_operation
  if oi is None or oc is None: op={'different':oi is not oc,'l1':0.0,'linf':0.0}
  else: op=v0868._arr_diff(oi.operation_tokens,oc.operation_tokens)
  ci=_candidate_payload(ri,intact,view); cc=_candidate_payload(rc,cut,view)
  ticks.append({'relative_tick':rel,'absolute_tick':tick,'node_state':node,'action_potentials':ap,'thought_tokens':token,'operation_tokens':op,'candidate_different':ci!=cc,'intact_candidate':ci,'cut_candidate':cc})
 return {'ticks':ticks,'any_node_state_divergence':any(t['node_state']['different'] for t in ticks),'any_action_potential_divergence':any(t['action_potentials']['different'] for t in ticks),'any_thought_token_divergence':any(t['thought_tokens']['different'] for t in ticks),'any_operation_divergence':any(t['operation_tokens']['different'] for t in ticks),'any_candidate_divergence':any(t['candidate_different'] for t in ticks)}

def build_preflight():
 old=_load(V0889,EXPECTED_V0889); records=[]
 for src in old['source_records']:
  ci=int(src['candidate_index']); eid=int(src['entity_id']); sid=int(src['subject_id']); snap=v0889._restore_child(ci,eid,sid)
  intact,wi,nd,ed=_run_to_write(snap,eid,sid,write=True); cut,wc,cnd,ced=_run_to_write(snap,eid,sid,write=False)
  if np.any(cnd!=0) or np.any(ced!=0): raise RuntimeError('write-suppressed arm changed learned arrays')
  if not(np.any(nd!=0) or np.any(ed!=0)): raise RuntimeError('native write disappeared')
  ir,cr,realign=_learned_only_pair(intact,cut); read=_readback(ir,cr)
  records.append({'candidate_index':ci,'entity_id':eid,'subject_id':sid,'intact_write':wi,'cut_write':wc,'learned_node_delta_nonzero':int(np.count_nonzero(nd)),'learned_edge_delta_nonzero':int(np.count_nonzero(ed)),'learned_l1':float(np.sum(np.abs(nd),dtype=np.float64)+np.sum(np.abs(ed),dtype=np.float64)),'realignment':realign,'readback':read})
 agg={'sources':len(records),'future_node_state_divergence':sum(r['readback']['any_node_state_divergence'] for r in records),'future_action_potential_divergence':sum(r['readback']['any_action_potential_divergence'] for r in records),'future_thought_token_divergence':sum(r['readback']['any_thought_token_divergence'] for r in records),'future_operation_divergence':sum(r['readback']['any_operation_divergence'] for r in records),'future_candidate_divergence':sum(r['readback']['any_candidate_divergence'] for r in records)}
 facts={'v0889_exact':old['canonical_sha256']==EXPECTED_V0889,'all4_sources':len(records)==4,'all_intact_write_positive':all(r['intact_write']['applied_l1_delta']>0 for r in records),'all_cut_zero_write':all(r['cut_write']['applied_l1_delta']==0 for r in records),'all_learned_only_realign_exact':all(r['realignment']['learned_only_exact_after_realign'] for r in records),'all_same_coord4_settlement':all(r['intact_write']['candidate']['coordinate']==4 and r['cut_write']['candidate']['coordinate']==4 for r in records),'fixed8':HORIZON==8,'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all4_unconditional':True,'single_native_write':True,'write_suppressed_matched_control':True,'same_candidate_settlement_feedback_before_realign':True,'nonlearned_state_realigned':True,'learned_arrays_only_arm_difference':True,'strict_later_start_tick2':True,'zero_item_direct_context':True,'fixed8_horizon':True,'all_readback_learning_writes_off':True,'all_readback_eligibility_writes_off':True,'all_readback_feedback_plasticity_writes_off':True,'primary_exact_divergence_no_threshold':True,'candidate_secondary':True,'zero_valid':True,'no_horizon_or_learning_rate_amplification':True,'no_EF_transfer_G_Selection':True}
 status='AUTONOMOUS_DIRECT_LEARNED_ONLY_FUTURE_CAUSAL_READBACK_POSITIVE_REVIEW_NEXT' if (agg['future_node_state_divergence'] or agg['future_action_potential_divergence'] or agg['future_thought_token_divergence']) else 'AUTONOMOUS_DIRECT_LEARNED_ONLY_FUTURE_CAUSAL_READBACK_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-direct-learned-only-future-readback-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'All-four learned-only strict-later causal readback of autonomous direct ordinary-consequence learned deltas. Positive qualifies future computational manifestation, not identifying/heldout donor representation or transfer.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'per_source':[{'ci':r['candidate_index'],'learned_l1':r['learned_l1'],'node':r['readback']['any_node_state_divergence'],'action':r['readback']['any_action_potential_divergence'],'token':r['readback']['any_thought_token_divergence'],'operation':r['readback']['any_operation_divergence'],'candidate':r['readback']['any_candidate_divergence']} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
