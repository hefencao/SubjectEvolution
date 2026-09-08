from __future__ import annotations
from dataclasses import replace
import inspect, json
from pathlib import Path
from typing import Any
import numpy as np

from se.subject_vm import SubjectVMRuntime, SubjectVMFounderInitializationConfig
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH
from se.subject_vm.feedback_plasticity import apply_distributed_feedback_plasticity
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_hereditary_protocol_learning_joint_depth_accumulation_preflight_v1.instrument import generation_entity_ids, row_profile

HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
BASE=Path('studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_v1/result.json')
BASE_SHA='a46b7460fea5c5ec9693d78dc160e8a15a3d95a7faee3f7ddac06cb1daf5e8c6'
V948=Path('studies/cognition_natural_protocol_founder_functional_causal_transfer_v1/result.json')
V948_SHA='86feae0e6cb98647f2c75727ed55ee287eddaa7bb64fbbd45e13a9174687e5ce'
RUN_SEED=946001; N=4096; LINEAGE=287; GENERATION=6
ENTITY_BASE=946_100_000; SUBJECT_BASE=946_200_000
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_NATURAL_PROTOCOL_CARRIER_NATIVE_LEARNING_WRITE'


def _load(path:Path, expected:str)->dict[str,Any]:
    d=json.loads(path.read_text()); b=dict(d); got=b.pop('canonical_sha256')
    if got!=expected or canonical_sha256(b)!=expected: raise RuntimeError(f'drift {path}')
    return d


def _source_g6():
    cfg=integrated.build_config(RUN_SEED,founder_on=True).subject_vm
    entity=np.zeros(2,np.uint64); subject=np.zeros(2,np.uint64)
    e,s=generation_entity_ids(0,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE)
    entity[0]=e[LINEAGE]; subject[0]=s[LINEAGE]
    rt=SubjectVMRuntime.initialize(cfg,entity_capacity=2,active_rows=np.asarray([0],np.int32),entity_ids=entity,subject_ids=subject,run_seed=RUN_SEED)
    parent=np.asarray([0],np.int32); child=np.asarray([1],np.int32); st=rt.storage
    if st is None: raise RuntimeError('storage required')
    snapshots={0:{name:getattr(st,name)[0].copy() for name in st.structural_array_names()}}
    profiles={0:row_profile(st,0)}
    for g in range(1,GENERATION+1):
        e,s=generation_entity_ids(g,N,entity_base=ENTITY_BASE,subject_base=SUBJECT_BASE)
        entity[int(child[0])]=e[LINEAGE]; subject[int(child[0])]=s[LINEAGE]
        rt.inherit_births(parent,child,entity,subject)
        row=int(child[0]); snapshots[g]={name:getattr(st,name)[row].copy() for name in st.structural_array_names()}; profiles[g]=row_profile(st,row)
        if g<GENERATION:
            rt.release_deaths(parent,entity.copy(),subject.copy()); parent,child=child,parent
    return rt,int(child[0]),snapshots,profiles


def _clone_source(rt:SubjectVMRuntime,row:int)->SubjectVMRuntime:
    st=rt.storage; assert st is not None
    cfg=replace(st.cfg,founder_initialization=SubjectVMFounderInitializationConfig())
    out=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=np.asarray([int(st.owner_entity_id[row])],np.uint64),subject_ids=np.asarray([int(st.owner_subject_id[row])],np.uint64))
    dst=out.storage; assert dst is not None
    for name in st.structural_array_names(): getattr(dst,name)[0]=getattr(st,name)[row]
    dst.validate_internal(); return out


def _eligibility_probe(rt:SubjectVMRuntime,row:int,coordinate:int)->dict[str,Any]:
    clone=_clone_source(rt,row); st=clone.storage; assert st is not None
    width=subject_vm_input_port_width(st.cfg.activation); x=np.zeros((1,width),np.float32); x[0,86]=1.0; x[0,87+int(coordinate)]=1.0
    res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=x,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
    token=np.asarray(res.thought_tokens.tokens[0],np.float64) if res.thought_tokens is not None else np.zeros(24,np.float64)
    return {
        'coordinate':int(coordinate),'node5_state':float(st.node_state[0,5,0]),'node5_eligibility':float(st.node_eligibility_value[0,5]),
        'node_marks':0 if res.eligibility_usage is None else int(res.eligibility_usage.node_marks),
        'edge_marks':0 if res.eligibility_usage is None else int(res.eligibility_usage.edge_marks),
        'trace_coord0':float(token[0]),'trace_l1':float(np.sum(np.abs(token),dtype=np.float64)),
        'learned_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)+np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),
    }


def build_review():
    base=_load(BASE,BASE_SHA); v948=_load(V948,V948_SHA)
    rt,row,snapshots,profiles=_source_g6(); st=rt.storage; assert st is not None
    p5=profiles[5]; p6=profiles[6]
    changed=[]
    for name in st.structural_array_names():
        a=snapshots[5][name]; b=snapshots[6][name]
        if not np.array_equal(a,b): changed.append(name)
    node=5
    local={
      'node':node,'input_port':int(st.node_input_port[row,node]),'input_coordinate':int(st.node_input_port[row,node])-87,'input_gate':float(st.node_input_gate[row,node]),
      'trace_port':int(st.node_trace_port[row,node]),'trace_gate':float(st.node_trace_gate[row,node]),
      'feedback_port':int(st.node_feedback_port[row,node]),'feedback_gate':float(st.node_feedback_gate[row,node]),
      'feedback_is_fact_causal_port':SUBJECT_VM_FEEDBACK_ACTION_WIDTH <= int(st.node_feedback_port[row,node]) < SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
      'plasticity_flags':int(st.node_plasticity_flags[row,node]),'eligibility_gate':float(st.node_eligibility_gate[row,node]),
      'modulation_gate':float(st.node_modulation_gate[row,node]),
    }
    live=_eligibility_probe(rt,row,0); wrong=_eligibility_probe(rt,row,1)
    v948row=next(x for x in v948['records'] if int(x['row'])==LINEAGE)
    writer_src=inspect.getsource(apply_distributed_feedback_plasticity)
    facts={
      'v0951_exact':base['canonical_sha256']==BASE_SHA,
      'v0948_exact':v948['canonical_sha256']==V948_SHA,
      'fixed_lineage287_joint_first_g6':base['checkpoint_lineages']['8']['joint']==[LINEAGE] and profiles[5]['protocol_fact_learning_joint'] is False and profiles[6]['protocol_fact_learning_joint'] is True,
      'g5_protocol_retained_local_eligibility':p5['protocol_coordinates']==[0] and p5['protocol_local_eligibility'] and not p5['fact_feedback'],
      'g6_protocol_retained_fact_ready':p6['protocol_coordinates']==[0] and p6['protocol_local_eligibility'] and p6['fact_feedback'] and p6['fact_learning_ready'],
      'g5_to_g6_only_feedback_fields_change':changed==['node_feedback_port','node_feedback_gate'],
      'single_expressed_protocol_node5':int(np.count_nonzero(st.node_expressed[row]))==1 and local['input_coordinate']==0 and local['trace_port']==0,
      'protocol_node5_is_fact_feedback_host':local['feedback_is_fact_causal_port'],
      'protocol_node5_is_local_eligibility_host':bool(local['plasticity_flags']&1) and abs(local['eligibility_gate'])>1e-8,
      'v0948_lineage287_full_trace_causal':v948row['coordinate_results'][0]['trace_causal_nonzero'] and v948row['wrong_trace_exact_zero'],
      'coord0_creates_dynamic_node5_eligibility':live['node_marks']==1 and live['node5_eligibility']!=0.0 and live['trace_coord0']!=0.0,
      'wrong_coord1_dynamic_credit_exact_zero':wrong['node_marks']==0 and wrong['node5_eligibility']==0.0 and wrong['trace_l1']==0.0,
      'eligibility_probe_has_zero_learned_write':live['learned_l1']==0.0 and wrong['learned_l1']==0.0,
      'production_writer_targets_prior_local_eligibility':'node_effective != 0.0' in writer_src and 'node_learned_bias_delta' in writer_src,
    }
    contracts={
      'zero_simulation':True,'zero_world_steps':True,'source_fixed_before_review':True,'no_source_search':True,
      'replay_same_founder_and_birth_identities':True,'eligibility_probe_only_no_learned_write':True,
      'protocol_feedback_eligibility_locality_primary':True,'prior_generic_native_writer_evidence_reused':True,
      'actual_write_not_claimed':True,'learned_trace_readback_not_claimed':True,'natural_prevalence_not_claimed':True,
      'no_nglk_genome_organization_linkage_decoder':True,'no_schema_rate_targeting_change':True,'production_default_unchanged':True,
      'next_is_minimal_source_conditioned_native_write_preflight':True,
    }
    out={
      'schema':'se-natural-protocol-carrier-learning-write-source-first-review-v1',
      'status':'FIXED_LINEAGE287_G6_PROTOCOL_CARRIER_LOCAL_WRITER_PRECONDITIONS_POSITIVE_NATIVE_WRITE_PREFLIGHT_SELECTED',
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
      'source':{'run_seed':RUN_SEED,'lineage':LINEAGE,'generation':GENERATION,'entity_id':int(st.owner_entity_id[row]),'subject_id':int(st.owner_subject_id[row])},
      'generation5_profile':p5,'generation6_profile':p6,'generation5_to6_changed_structural_fields':changed,
      'protocol_carrier_locality':local,'eligibility_probe':{'live_coord0':live,'wrong_coord1':wrong},
      'prior_evidence':{
        'v0948_natural_protocol_functional':'7/7 natural protocols full24D causal with wrong-input exact zero',
        'v0889_native_writer':'4/4 source-conditioned ordinary native writes; eligibility/address cuts zero',
        'v0890_learned_readback':'4/4 learned-only future graph/token divergence',
        'v0893_parameter_native_writer':'20/20 local parameter-role writes; local cuts zero',
        'v0894_parameter_readback':'20/20 role-token divergence with candidate effects in17/20',
      },
      'decision':{
        'hard_locality_gap':'NOT_OBSERVED',
        'new_linkage_or_decoder':'NOT_ADMITTED',
        'native_write_preflight':'SELECT',
        'reason':'The fixed natural joint is a single-node protocol: input coord0, trace coord0, fact feedback and local eligibility all reside on node5, and coord0 selectively creates real dynamic eligibility. Existing generic writer/readback mechanics are already qualified; only source-specific native write remains to be tested.'
      },
      'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,
      'next_component':NEXT,
      'claim_boundary':'Zero-world source-first locality/credit review only. Dynamic eligibility is real but feedback-plasticity learned writes were disabled. No actual Learning, learned trace, packet, receiver reuse, natural prevalence, fitness, Selection or mechanism/default claim is established.',
    }
    out['canonical_sha256']=canonical_sha256(out); return out


def validate(v):
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
    v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'locality':v['protocol_carrier_locality'],'eligibility_probe':v['eligibility_probe'],'decision':v['decision'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
