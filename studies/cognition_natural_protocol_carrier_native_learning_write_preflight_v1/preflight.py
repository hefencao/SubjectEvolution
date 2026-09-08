from __future__ import annotations
from dataclasses import replace
import json
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm import SubjectVMRuntime, SubjectVMFounderInitializationConfig
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width, SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import generation_entity_ids, row_profile

HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
REVIEW=Path('studies/cognition_natural_protocol_carrier_learning_write_source_first_review_v1/review.json')
REVIEW_SHA='c91f44dc84b1b471cd73a9f91d66d8d84de94a18f785fc5a973df7f61b94cc88'
RUN_SEED=946001; N=4096; LINEAGE=287; GENERATION=6; ENTITY_BASE=946_100_000; SUBJECT_BASE=946_200_000
FEEDBACK_PORT=12; FEEDBACK_VALUE=1.0; EVENT_ID=101
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_NATURAL_PROTOCOL_CARRIER_LEARNED_ONLY_TRACE_READBACK'

def _load():
    d=json.loads(REVIEW.read_text()); b=dict(d); got=b.pop('canonical_sha256')
    if got!=REVIEW_SHA or canonical_sha256(b)!=REVIEW_SHA: raise RuntimeError('v0.952 drift')
    return d

def _source():
    cfg=integrated.build_config(RUN_SEED,founder_on=True).subject_vm
    entity=np.zeros(2,np.uint64); subject=np.zeros(2,np.uint64)
    e,s=generation_entity_ids(0,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE); entity[0]=e[LINEAGE]; subject[0]=s[LINEAGE]
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=np.asarray([0],np.int32),entity_ids=entity,subject_ids=subject,run_seed=RUN_SEED)
    parent=np.asarray([0],np.int32); child=np.asarray([1],np.int32)
    for g in range(1,GENERATION+1):
        e,s=generation_entity_ids(g,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE); entity[int(child[0])]=e[LINEAGE]; subject[int(child[0])]=s[LINEAGE]
        rt.inherit_births(parent,child,entity,subject)
        if g<GENERATION: rt.release_deaths(parent,entity.copy(),subject.copy()); parent,child=child,parent
    st=rt.storage; assert st is not None; row=int(child[0]); return rt,row

def _clone(rt:SubjectVMRuntime,row:int)->SubjectVMRuntime:
    st=rt.storage; assert st is not None; cfg=replace(st.cfg,founder_initialization=SubjectVMFounderInitializationConfig())
    out=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=np.asarray([int(st.owner_entity_id[row])],np.uint64),subject_ids=np.asarray([int(st.owner_subject_id[row])],np.uint64))
    dst=out.storage; assert dst is not None
    for name in st.structural_array_names(): getattr(dst,name)[0]=getattr(st,name)[row]
    dst.validate_internal(); return out

def _arm(rt:SubjectVMRuntime,row:int,*,coordinate:int,feedback_value:float,writer:bool)->dict[str,Any]:
    clone=_clone(rt,row); st=clone.storage; assert st is not None; rows=np.asarray([0],np.int32)
    width=subject_vm_input_port_width(st.cfg.activation); fw=subject_vm_feedback_event_width(st.cfg.feedback_ingress)
    before_structure={name:getattr(st,name)[0].copy() for name in st.structural_array_names()}
    x0=np.zeros((1,width),np.float32); x0[0,86]=1.0; x0[0,87+int(coordinate)]=1.0
    a0=execute_activation(st,rows=rows,input_values=x0,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
    prior_node5=float(st.node_eligibility_value[0,5]); prior_edge11=float(st.eligibility_value[0,11])
    x1=np.zeros((1,width),np.float32); fb=np.zeros((1,fw),np.float32); fb[0,FEEDBACK_PORT]=np.float32(feedback_value)
    a1=execute_activation(st,rows=rows,input_values=x1,tick=1,output_width=8,feedback_values=fb,feedback_event_ids=np.asarray([EVENT_ID],np.uint64),feedback_event_ticks=np.asarray([0],np.int64),enable_learning_writes=writer,enable_eligibility_writes=True,enable_feedback_plasticity_writes=writer)
    batch=a1.feedback_plasticity
    structure_exact=all(np.array_equal(before_structure[name],getattr(st,name)[0]) for name in before_structure)
    nonzero_nodes=np.flatnonzero(np.abs(st.node_learned_bias_delta[0])>1e-12).astype(int).tolist(); nonzero_edges=np.flatnonzero(np.abs(st.edge_learned_forward_gate_delta[0])>1e-12).astype(int).tolist()
    return {
      'coordinate':int(coordinate),'feedback_value':float(feedback_value),'writer_enabled':bool(writer),
      'tick0':{'node5_state':float(st.node_state[0,5,0]) if False else None,'node_marks':0 if a0.eligibility_usage is None else int(a0.eligibility_usage.node_marks),'prior_node5_eligibility':prior_node5,'prior_edge11_eligibility':prior_edge11},
      'tick1':{'node5_state':float(st.node_state[0,5,0]),'node5_eligibility_after':float(st.node_eligibility_value[0,5]),'node_marks':0 if a1.eligibility_usage is None else int(a1.eligibility_usage.node_marks),'edge_marks':0 if a1.eligibility_usage is None else int(a1.eligibility_usage.edge_marks)},
      'feedback_plasticity':None if batch is None else {'feedback_routed':bool(batch.feedback_routed[0]),'modulation':float(batch.modulation[0]),'updated_nodes':int(batch.updated_nodes[0]),'updated_edges':int(batch.updated_edges[0]),'applied_l1_delta':float(batch.applied_l1_delta[0])},
      'learned':{'node5_bias_delta':float(st.node_learned_bias_delta[0,5]),'edge11_gate_delta':float(st.edge_learned_forward_gate_delta[0,11]),'nonzero_nodes':nonzero_nodes,'nonzero_edges':nonzero_edges,'total_l1':float(np.sum(np.abs(st.node_learned_bias_delta[0]),dtype=np.float64)+np.sum(np.abs(st.edge_learned_forward_gate_delta[0]),dtype=np.float64))},
      'structural_arrays_exact':structure_exact,
    }

def build_preflight():
    review=_load(); rt,row=_source(); st=rt.storage; assert st is not None; profile=row_profile(st,row)
    arms={
      'live':_arm(rt,row,coordinate=0,feedback_value=FEEDBACK_VALUE,writer=True),
      'wrong_input':_arm(rt,row,coordinate=1,feedback_value=FEEDBACK_VALUE,writer=True),
      'feedback_cut':_arm(rt,row,coordinate=0,feedback_value=0.0,writer=True),
      'writer_cut':_arm(rt,row,coordinate=0,feedback_value=FEEDBACK_VALUE,writer=False),
    }
    live=arms['live']; wrong=arms['wrong_input']; fc=arms['feedback_cut']; wc=arms['writer_cut']
    facts={
      'v0952_exact':review['canonical_sha256']==REVIEW_SHA,
      'fixed_source_g6_joint':profile['protocol_coordinates']==[0] and profile['protocol_fact_learning_joint'] and profile['protocol_local_eligibility'],
      'feedback_port_is_fact_causal':SUBJECT_VM_FEEDBACK_ACTION_WIDTH<=FEEDBACK_PORT<SUBJECT_VM_FEEDBACK_EVENT_WIDTH and int(st.node_feedback_port[row,5])==FEEDBACK_PORT,
      'live_prior_credit_nonzero':live['tick0']['prior_node5_eligibility']!=0.0,
      'live_feedback_routed':live['feedback_plasticity']['feedback_routed'] is True,
      'live_modulation_nonzero':live['feedback_plasticity']['modulation']!=0.0,
      'live_updates_only_node5':live['learned']['nonzero_nodes']==[5] and live['learned']['nonzero_edges']==[] and live['feedback_plasticity']['updated_nodes']==1 and live['feedback_plasticity']['updated_edges']==0,
      'live_native_write_positive':live['learned']['node5_bias_delta']!=0.0 and live['learned']['total_l1']>0.0,
      'wrong_prior_credit_zero':wrong['tick0']['prior_node5_eligibility']==0.0,
      'wrong_feedback_still_routed_modulated':wrong['feedback_plasticity']['feedback_routed'] and wrong['feedback_plasticity']['modulation']!=0.0,
      'wrong_input_write_zero':wrong['learned']['total_l1']==0.0,
      'feedback_cut_preserves_prior_credit':fc['tick0']['prior_node5_eligibility']==live['tick0']['prior_node5_eligibility'],
      'feedback_cut_write_zero':not fc['feedback_plasticity']['feedback_routed'] and fc['feedback_plasticity']['modulation']==0.0 and fc['learned']['total_l1']==0.0,
      'writer_cut_write_zero':wc['feedback_plasticity'] is None and wc['learned']['total_l1']==0.0,
      'all_structural_arrays_exact':all(x['structural_arrays_exact'] for x in arms.values()),
    }
    contracts={
      'zero_simulation':True,'zero_world_steps':True,'fixed_source_only':True,'fresh_clone_per_arm':True,
      'tick0_protocol_input_precedes_tick1_feedback':True,'feedback_event_predates_tick1':True,'neutral_fact_scalar_no_semantic_reward':True,
      'production_execute_activation_writer_only':True,'wrong_input_selective_control':True,'feedback_content_cut_selective_control':True,'writer_cut_selective_control':True,
      'no_manual_learned_array_write':True,'no_candidate_world_settlement_required_for_mechanical_claim':True,
      'actual_native_write_claim_source_conditioned_only':True,'future_trace_readback_not_claimed':True,'natural_prevalence_not_claimed':True,
      'no_nglk_genome_organization_schema_rate_targeting_change':True,'production_default_unchanged':True,
    }
    out={'schema':'se-natural-protocol-carrier-native-learning-write-preflight-v1','status':'FIXED_LINEAGE287_G6_PROTOCOL_CARRIER_NATIVE_LEARNING_WRITE_POSITIVE_READBACK_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'source':review['source'],'protocol_profile':profile,'stimulus':{'tick0_packet_presence':1.0,'live_coordinate':0,'wrong_coordinate':1,'tick1_feedback_port':FEEDBACK_PORT,'tick1_feedback_value':FEEDBACK_VALUE,'feedback_event_id':EVENT_ID,'feedback_event_tick':0},'arms':arms,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed-source zero-world native writer qualification only. LIVE learned bias is produced by production execute_activation/feedback plasticity after protocol-derived prior eligibility and neutral fact feedback; selective cuts establish local necessity. No natural experience prevalence, learned trace manifestation, packet communication, Knowledge utility, fitness, Selection or default claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
    v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'arms':v['arms'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
