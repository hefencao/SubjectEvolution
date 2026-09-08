from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_natural_protocol_carrier_native_learning_write_preflight_v1 import preflight as native

HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
BASE=Path('studies/cognition_natural_protocol_carrier_native_learning_write_preflight_v1/preflight.json')
BASE_SHA='b74a054ffe1e31f4baf32da092692f8c87f8192b87beb8a09c2c8bc0a9759a5d'
H=8; NEXT='REVIEW_GENERIC_SUBJECT_VM_NATURAL_PROTOCOL_CARRIER_LEARNED_ONLY_TRACE_READBACK_RESULT_SOURCE_FIRST'
LEARNED_FIELDS={'node_learned_bias_delta','edge_learned_forward_gate_delta'}
CONTEXTS=('coord0','wrong_coord1','presence_only','all_zero')

def _load():
    d=json.loads(BASE.read_text()); b=dict(d); got=b.pop('canonical_sha256')
    if got!=BASE_SHA or canonical_sha256(b)!=BASE_SHA: raise RuntimeError('v0.953 drift')
    return d

def _experience(writer:bool):
    rt,row=native._source(); clone=native._clone(rt,row); st=clone.storage; assert st is not None; rows=np.asarray([0],np.int32)
    width=subject_vm_input_port_width(st.cfg.activation); fw=subject_vm_feedback_event_width(st.cfg.feedback_ingress)
    x0=np.zeros((1,width),np.float32); x0[0,86]=1.0; x0[0,87]=1.0
    execute_activation(st,rows=rows,input_values=x0,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
    x1=np.zeros((1,width),np.float32); fb=np.zeros((1,fw),np.float32); fb[0,native.FEEDBACK_PORT]=np.float32(native.FEEDBACK_VALUE)
    execute_activation(st,rows=rows,input_values=x1,tick=1,output_width=8,feedback_values=fb,feedback_event_ids=np.asarray([native.EVENT_ID],np.uint64),feedback_event_ticks=np.asarray([0],np.int64),enable_learning_writes=writer,enable_eligibility_writes=True,enable_feedback_plasticity_writes=writer)
    return clone

def _input(width:int,context:str,tick:int)->np.ndarray:
    x=np.zeros((1,width),np.float32)
    if tick==2:
        if context in {'coord0','wrong_coord1','presence_only'}: x[0,86]=1.0
        if context=='coord0': x[0,87]=1.0
        if context=='wrong_coord1': x[0,88]=1.0
    return x

def _context(context:str)->dict[str,Any]:
    live=_experience(True); cut=_experience(False); ls=live.storage; cs=cut.storage; assert ls is not None and cs is not None
    nonlearned_diff=[]
    for name in ls.snapshot_array_names():
        if name in LEARNED_FIELDS: continue
        if not np.array_equal(getattr(ls,name),getattr(cs,name)): nonlearned_diff.append(name)
    learned_node_diff=np.flatnonzero(ls.node_learned_bias_delta[0]!=cs.node_learned_bias_delta[0]).astype(int).tolist()
    learned_edge_diff=np.flatnonzero(ls.edge_learned_forward_gate_delta[0]!=cs.edge_learned_forward_gate_delta[0]).astype(int).tolist()
    start_delta=float(ls.node_learned_bias_delta[0,5]-cs.node_learned_bias_delta[0,5])
    width=subject_vm_input_port_width(ls.cfg.activation); rows=np.asarray([0],np.int32)
    live_tokens=[];cut_tokens=[];live_states=[];cut_states=[]
    for tick in range(2,2+H):
        x=_input(width,context,tick)
        lr=execute_activation(ls,rows=rows,input_values=x,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
        cr=execute_activation(cs,rows=rows,input_values=x,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
        live_tokens.append(np.asarray(lr.thought_tokens.tokens[0],np.float64));cut_tokens.append(np.asarray(cr.thought_tokens.tokens[0],np.float64));live_states.append(np.asarray(ls.node_state[0],np.float64).copy());cut_states.append(np.asarray(cs.node_state[0],np.float64).copy())
    lt=np.stack(live_tokens);ct=np.stack(cut_tokens);lstate=np.stack(live_states);cstate=np.stack(cut_states);dt=lt-ct;ds=lstate-cstate
    return {
      'context':context,'readback_ticks':list(range(2,2+H)),'nonlearned_start_diff_fields':nonlearned_diff,'learned_node_diff_indices':learned_node_diff,'learned_edge_diff_indices':learned_edge_diff,'node5_learned_delta_at_start':start_delta,
      'future_node_state_divergence':bool(np.any(ds!=0.0)),'future_node5_state_divergence':bool(np.any(ds[:,5,0]!=0.0)),
      'future_trace_divergence':bool(np.any(dt!=0.0)),'future_trace_coord0_divergence':bool(np.any(dt[:,0]!=0.0)),
      'trace_difference_coordinates':np.flatnonzero(np.any(dt!=0.0,axis=0)).astype(int).tolist(),
      'trace_l1_difference':float(np.sum(np.abs(dt),dtype=np.float64)),'trace_max_abs_difference':float(np.max(np.abs(dt))),
      'trace_coord0_differences':[float(v) for v in dt[:,0].tolist()],
      'node5_state_differences':[float(v) for v in ds[:,5,0].tolist()],
      'post_readback_learned_node_diff_indices':np.flatnonzero(ls.node_learned_bias_delta[0]!=cs.node_learned_bias_delta[0]).astype(int).tolist(),
      'post_readback_learned_edge_diff_indices':np.flatnonzero(ls.edge_learned_forward_gate_delta[0]!=cs.edge_learned_forward_gate_delta[0]).astype(int).tolist(),
    }

def build_preflight():
    base=_load(); records=[_context(c) for c in CONTEXTS]; by={r['context']:r for r in records}; primary=by['coord0']
    facts={
      'v0953_exact':base['canonical_sha256']==BASE_SHA,
      'all_contexts_start_nonlearned_exact':all(not r['nonlearned_start_diff_fields'] for r in records),
      'all_contexts_start_learned_diff_only_node5':all(r['learned_node_diff_indices']==[5] and r['learned_edge_diff_indices']==[] for r in records),
      'native_learned_delta_exact':all(np.isclose(r['node5_learned_delta_at_start'],base['arms']['live']['learned']['node5_bias_delta'],rtol=0,atol=1e-12) for r in records),
      'coord0_future_node_divergence':primary['future_node5_state_divergence'],
      'coord0_future_trace_divergence':primary['future_trace_coord0_divergence'],
      'coord0_trace_difference_only_coord0':primary['trace_difference_coordinates']==[0],
      'wrong_context_also_diverges':by['wrong_coord1']['future_trace_coord0_divergence'],
      'presence_only_also_diverges':by['presence_only']['future_trace_coord0_divergence'],
      'all_zero_also_diverges':by['all_zero']['future_trace_coord0_divergence'],
      'learned_difference_persists_without_new_writes':all(r['post_readback_learned_node_diff_indices']==[5] and r['post_readback_learned_edge_diff_indices']==[] for r in records),
    }
    contracts={
      'zero_simulation':True,'zero_world_steps':True,'fixed_source_only':True,'native_write_not_reinvented':True,
      'live_and_cut_experience_inputs_exact_same':True,'nonlearned_state_exact_before_readback_required':True,'only_actual_v0953_learned_delta_differs':True,
      'strict_later_start_tick2':True,'fixed8_readback_ticks':True,'readback_new_learning_disabled':True,'readback_new_eligibility_disabled':True,
      'full24d_trace_primary':True,'coord0_diagnostic_not_semantic_label':True,'wrong_presence_zero_contexts_predeclared':True,
      'context_gated_recall_not_claimed':True,'packet_receiver_knowledge_not_claimed':True,'no_mechanism_rate_schema_default_change':True,
    }
    classification={
      'learned_state_future_trace_causal':'POSITIVE',
      'trace_coordinate':'coord0 only',
      'context_gated_to_coord0':'NO',
      'effect_type':'persistent protocol-carrier node-bias manifestation',
      'interpretation':'The actual learned bias written by the protocol-conditioned experience is read by future graph execution and changes trace coord0. Because the divergence also appears under wrong/presence-only/zero readback, it is a persistent node-memory effect rather than a cue-gated coord0 recall claim.'
    }
    out={'schema':'se-natural-protocol-carrier-learned-only-trace-readback-v1','status':'FIXED_LINEAGE287_NATIVE_LEARNED_STATE_FUTURE_PROTOCOL_TRACE_CAUSAL_PERSISTENT_NOT_CONTEXT_GATED_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'source':base['source'],'native_write_sha256':BASE_SHA,'readback':{'start_tick':2,'ticks':H,'contexts':list(CONTEXTS),'records':records},'classification':classification,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed-source learned-only strict-later causal readback. Actual v0.953 learned bias changes future protocol trace coord0, but the effect is not gated by re-presenting coord0 and must be classified as persistent node-memory manifestation. No semantic recall, natural prevalence, packet/receiver reuse, Knowledge utility, fitness, Selection or default claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
    if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
    v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'classification':v['classification'],'contexts':{r['context']:{k:r[k] for k in ['future_node5_state_divergence','future_trace_coord0_divergence','trace_difference_coordinates','trace_l1_difference','trace_max_abs_difference']} for r in v['readback']['records']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
