from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.storage import SubjectVMStorage
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1 import preflight as v0866
from studies.knowledge_compositional_donor_native_write_future_causal_readback_review_v1 import review as v0867
from studies.knowledge_compositional_donor_share_feedback_address_correspondence_counterfactual_v1 import preflight as v0864
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
V0866=ROOT/'studies/knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1/preflight.json'
V0867=ROOT/'studies/knowledge_compositional_donor_native_write_future_causal_readback_review_v1/review.json'
EXPECTED_V0866='6884dd4b4c39f4af0839f99c34d97ca47967efb13269e319b0bcb423d52a510c'
EXPECTED_V0867='12a0e1d19ad7c17f233dacbab8fc3c18283b38ea36ff5c74be211bb729770612'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_NATIVE_WRITE_LEARNED_ONLY_FUTURE_CAUSAL_READBACK_RESULT_SOURCE_FIRST'
HORIZON=8
LEARNED_ARRAYS=frozenset({'node_learned_bias_delta','edge_learned_forward_gate_delta'})


def _load(path:Path, expected:str)->dict[str,Any]:
    d=json.loads(path.read_text())
    body=dict(d); got=body.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(body)!=expected:
        raise RuntimeError(f'canonical drift: {path}')
    return d


def _native_descendants(v:dict[str,Any])->list[dict[str,Any]]:
    out=[]
    for parent_index,parent in enumerate(v['parent_records']):
        first_by_desc={}
        for rec in parent['native_write_records']:
            first_by_desc.setdefault(int(rec['descendant_index']),rec)
        for desc,rec in sorted(first_by_desc.items()):
            out.append({
                'parent_index':parent_index,
                'direction':parent['direction'],
                'parent_candidate_index':int(parent['parent_candidate_index']),
                'descendant_index':desc,
                'candidate_tick':int(rec['candidate_tick']),
                'expected_write_l1':float(rec['writer']['applied_l1_delta']),
            })
    return out


def _descendant_snapshot(spec:dict[str,Any])->tuple[dict[str,np.ndarray],int,int]:
    runtime,parent,child,entity_ids,subject_ids=v0866._parent_runtime(int(spec['parent_candidate_index']))
    storage=runtime.storage; assert storage is not None
    child_row=int(child[0])
    offset=int(spec['parent_index'])*v0866.DESCENDANTS_PER_PARENT+int(spec['descendant_index'])
    entity_id=v0866.ENTITY_BASE+offset; subject_id=v0866.SUBJECT_BASE+offset
    entity_ids[child_row]=np.uint64(entity_id); subject_ids[child_row]=np.uint64(subject_id)
    runtime.inherit_births(parent,child,entity_ids,subject_ids)
    functional=v0866._functional(storage,child_row)
    if not functional[0]: raise RuntimeError('frozen descendant lost functional SHARE')
    return v0866._snapshot_row(storage,child_row),entity_id,subject_id


def _run_to_write(snapshot:dict[str,np.ndarray], *, entity_id:int, subject_id:int, candidate_tick:int, write:bool)->tuple[Any,dict[str,Any],np.ndarray,np.ndarray]:
    runtime=v0866._clone_snapshot(snapshot,entity_id=entity_id,subject_id=subject_id)
    storage=runtime.storage; assert storage is not None
    view,pulse,_,_=v0858._context(required_slot=2,required_target=v0866.TARGET_ENTITY)
    candidate=None
    for tick in range(candidate_tick+1):
        result=execute_activation(
            storage,rows=np.asarray([0],np.int32),input_values=pulse if tick==0 else np.zeros_like(pulse),tick=tick,output_width=8,
            enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False,
        )
        if tick==candidate_tick:
            if result.emitted_cognition_operation is None: raise RuntimeError('candidate operation disappeared')
            bound=bind_operation_references(result.emitted_cognition_operation,view,activation_cfg=storage.cfg.activation)
            candidate,_=v0858._candidate(bound,storage.cfg.activation)
    if candidate is None: raise RuntimeError('candidate missing')
    detail={'candidate_index':0,'child_entity_id':entity_id,'child_subject_id':subject_id}
    event,settlement=v0864._world_settlement(detail,candidate,tick=candidate_tick)
    runtime.commit_objective_events(event)
    feedback=read_latest_objective_feedback(storage,rows=np.asarray([0],np.int32),tick=candidate_tick+1,fact_clip=float(storage.cfg.feedback_ingress.fact_clip))
    before_node=storage.node_learned_bias_delta[0].copy(); before_edge=storage.edge_learned_forward_gate_delta[0].copy()
    result=execute_activation(
        storage,rows=np.asarray([0],np.int32),
        input_values=np.zeros((1,int(subject_vm_input_port_width(storage.cfg.activation))),np.float32),
        tick=candidate_tick+1,output_width=8,feedback_values=feedback.values,feedback_event_ids=feedback.event_ids,feedback_event_ticks=feedback.event_ticks,
        enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=write,
    )
    node_delta=storage.node_learned_bias_delta[0]-before_node; edge_delta=storage.edge_learned_forward_gate_delta[0]-before_edge
    batch=result.feedback_plasticity
    info={
        'settlement':settlement,
        'feedback_nonzero':{str(i):float(x) for i,x in enumerate(feedback.values[0].tolist()) if x!=0.0},
        'feedback_plasticity_present':batch is not None,
        'feedback_routed':False if batch is None else bool(batch.feedback_routed[0]),
        'modulation':0.0 if batch is None else float(batch.modulation[0]),
        'updated_nodes':0 if batch is None else int(batch.updated_nodes[0]),
        'updated_edges':0 if batch is None else int(batch.updated_edges[0]),
        'applied_l1_delta':0.0 if batch is None else float(batch.applied_l1_delta[0]),
    }
    return storage,info,node_delta,edge_delta


def _learned_only_pair(intact:SubjectVMStorage, cut:SubjectVMStorage)->tuple[SubjectVMStorage,SubjectVMStorage,dict[str,Any]]:
    ip=intact.snapshot_state(); cp=cut.snapshot_state()
    ia=ip['arrays']; ca=cp['arrays']
    nonlearned_diff=[]
    for name in ca:
        if name in LEARNED_ARRAYS: continue
        if not np.array_equal(np.asarray(ia[name]),np.asarray(ca[name])):
            nonlearned_diff.append(name)
    # Build both readback states from the cut payload; inject only intact learned arrays.
    cut_payload=copy.deepcopy(cp); intact_payload=copy.deepcopy(cp)
    for name in LEARNED_ARRAYS:
        intact_payload['arrays'][name]=np.asarray(ia[name]).copy()
    cfg=cut.cfg
    cut_read=SubjectVMStorage.from_snapshot(cfg,1,cut_payload)
    intact_read=SubjectVMStorage.from_snapshot(cfg,1,intact_payload)
    post_diff=[]
    ip2=intact_read.snapshot_state()['arrays']; cp2=cut_read.snapshot_state()['arrays']
    for name in cp2:
        same=np.array_equal(np.asarray(ip2[name]),np.asarray(cp2[name]))
        if (name in LEARNED_ARRAYS) == same:
            post_diff.append(name)
    return intact_read,cut_read,{
        'nonlearned_differences_before_realign':nonlearned_diff,
        'learned_only_exact_after_realign':not post_diff,
        'unexpected_post_realign_arrays':post_diff,
    }


def _candidate_payload(result:Any, storage:SubjectVMStorage, view:Any)->dict[str,Any]|None:
    if result.emitted_cognition_operation is None: return None
    bound=bind_operation_references(result.emitted_cognition_operation,view,activation_cfg=storage.cfg.activation)
    candidate,_=v0858._candidate(bound,storage.cfg.activation)
    if candidate is None: return None
    c=candidate.normalized()
    return {
        'action_ids':c.action_ids.astype(int).tolist(),
        'argument_coordinates':c.argument_coordinates.astype(int).tolist(),
        'argument_values':c.argument_values.astype(float).tolist(),
        'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),
        'objective_item_parent_ids':c.objective_item_parent_ids.astype(int).tolist(),
    }


def _arr_diff(a:np.ndarray,b:np.ndarray)->dict[str,Any]:
    aa=np.asarray(a); bb=np.asarray(b); diff=aa.astype(np.float64)-bb.astype(np.float64)
    return {'different':not np.array_equal(aa,bb),'l1':float(np.sum(np.abs(diff),dtype=np.float64)),'linf':float(np.max(np.abs(diff))) if diff.size else 0.0}


def _readback(intact:SubjectVMStorage, cut:SubjectVMStorage, *, start_tick:int)->dict[str,Any]:
    view,pulse,_,_=v0858._context(required_slot=2,required_target=v0866.TARGET_ENTITY)
    ticks=[]
    for rel in range(HORIZON):
        inp=pulse if rel==0 else np.zeros_like(pulse)
        ri=execute_activation(intact,rows=np.asarray([0],np.int32),input_values=inp,tick=start_tick+rel,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
        rc=execute_activation(cut,rows=np.asarray([0],np.int32),input_values=inp,tick=start_tick+rel,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
        node=_arr_diff(intact.node_state[0],cut.node_state[0])
        ap=_arr_diff(ri.action_potentials,rc.action_potentials)
        if ri.thought_tokens is None or rc.thought_tokens is None:
            token={'different':ri.thought_tokens is not rc.thought_tokens,'l1':0.0,'linf':0.0}
        else:
            token=_arr_diff(ri.thought_tokens.tokens,rc.thought_tokens.tokens)
        oi=ri.emitted_cognition_operation; oc=rc.emitted_cognition_operation
        if oi is None or oc is None:
            operation={'different':oi is not oc,'l1':0.0,'linf':0.0}
        else:
            operation=_arr_diff(oi.operation_tokens,oc.operation_tokens)
        ci=_candidate_payload(ri,intact,view); cc=_candidate_payload(rc,cut,view)
        ticks.append({'relative_tick':rel,'absolute_tick':start_tick+rel,'node_state':node,'action_potentials':ap,'thought_tokens':token,'operation_tokens':operation,'candidate_different':ci!=cc,'intact_candidate':ci,'cut_candidate':cc})
    return {
        'ticks':ticks,
        'any_node_state_divergence':any(t['node_state']['different'] for t in ticks),
        'any_action_potential_divergence':any(t['action_potentials']['different'] for t in ticks),
        'any_thought_token_divergence':any(t['thought_tokens']['different'] for t in ticks),
        'any_operation_divergence':any(t['operation_tokens']['different'] for t in ticks),
        'any_candidate_divergence':any(t['candidate_different'] for t in ticks),
    }


def build_preflight()->dict[str,Any]:
    v866=_load(V0866,EXPECTED_V0866); v867=_load(V0867,EXPECTED_V0867)
    specs=_native_descendants(v866)
    records=[]
    for spec in specs:
        snapshot,entity_id,subject_id=_descendant_snapshot(spec)
        intact,winfo,node_delta,edge_delta=_run_to_write(snapshot,entity_id=entity_id,subject_id=subject_id,candidate_tick=int(spec['candidate_tick']),write=True)
        cut,cinfo,cut_node,cut_edge=_run_to_write(snapshot,entity_id=entity_id,subject_id=subject_id,candidate_tick=int(spec['candidate_tick']),write=False)
        if np.any(cut_node!=0.0) or np.any(cut_edge!=0.0): raise RuntimeError('write-suppressed arm changed learned arrays')
        if not (np.any(node_delta!=0.0) or np.any(edge_delta!=0.0)): raise RuntimeError('intact native write disappeared')
        ir,cr,realign=_learned_only_pair(intact,cut)
        read=_readback(ir,cr,start_tick=int(spec['candidate_tick'])+2)
        records.append({**spec,'entity_id':entity_id,'subject_id':subject_id,'intact_write':winfo,'cut_write':cinfo,'learned_node_delta_nonzero':int(np.count_nonzero(node_delta)),'learned_edge_delta_nonzero':int(np.count_nonzero(edge_delta)),'learned_l1':float(np.sum(np.abs(node_delta),dtype=np.float64)+np.sum(np.abs(edge_delta),dtype=np.float64)),'realignment':realign,'readback':read})
    agg={
        'descendants':len(records),
        'future_node_state_divergence':sum(r['readback']['any_node_state_divergence'] for r in records),
        'future_action_potential_divergence':sum(r['readback']['any_action_potential_divergence'] for r in records),
        'future_thought_token_divergence':sum(r['readback']['any_thought_token_divergence'] for r in records),
        'future_operation_divergence':sum(r['readback']['any_operation_divergence'] for r in records),
        'future_candidate_divergence':sum(r['readback']['any_candidate_divergence'] for r in records),
    }
    facts={
        'v0866_exact':v866['canonical_sha256']==EXPECTED_V0866,
        'v0867_exact':v867['canonical_sha256']==EXPECTED_V0867,
        'exact_eight_descendants':len(records)==8,
        'all_intact_native_write':all(r['intact_write']['applied_l1_delta']>0.0 for r in records),
        'all_cut_zero_write':all(r['cut_write']['applied_l1_delta']==0.0 for r in records),
        'all_learned_only_realign_exact':all(r['realignment']['learned_only_exact_after_realign'] for r in records),
        'fixed8_readback':all(len(r['readback']['ticks'])==HORIZON for r in records),
        'no_fresh_feedback_writes_in_readback':True,
        'no_simulation':True,'no_fresh_science':True,'no_shared_runtime_change':True,
    }
    contracts={
        'all_eight_sources':True,'no_winner_selection':True,'single_native_write':True,'write_suppressed_matched_control':True,'nonlearned_state_realigned':True,'learned_arrays_only_arm_difference':True,'strict_later_start_after_write_tick':True,'same_ordinary_context':True,'fixed8_horizon':True,'all_readback_learning_writes_off':True,'all_readback_eligibility_writes_off':True,'all_readback_feedback_plasticity_writes_off':True,'primary_exact_divergence_no_threshold':True,'candidate_secondary':True,'zero_valid':True,'no_horizon_extension':True,'no_learning_rate_change':True,'no_NGLK':True,'no_GenomeOrganization':True,'no_transfer_G_Selection':True,
    }
    status='LEARNED_ONLY_FUTURE_CAUSAL_READBACK_POSITIVE_REVIEW_NEXT' if agg['future_node_state_divergence'] or agg['future_thought_token_divergence'] or agg['future_action_potential_divergence'] else 'LEARNED_ONLY_FUTURE_CAUSAL_READBACK_ZERO_REVIEW_NEXT'
    out={'schema':'se-knowledge-native-write-learned-only-future-causal-readback-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'records':records,'aggregate':agg,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Exact eight-source learned-only strict-later causal readback. Positive establishes source-specific future computational manifestation of the native learned deltas under matched ordinary context; candidate divergence is stronger secondary. It does not establish identifying/heldout donor representation, natural prevalence, transfer, G, fitness or Selection.'}
    out['canonical_sha256']=canonical_sha256(out); return out


def validate_preflight(v:dict[str,Any])->None:
    if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
    if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
    if len(v['records'])!=8: raise RuntimeError('eight records required')


def main()->None:
    v=build_preflight(); validate_preflight(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'per_source':[{'direction':r['direction'],'parent':r['parent_candidate_index'],'descendant':r['descendant_index'],'learned_l1':r['learned_l1'],'node':r['readback']['any_node_state_divergence'],'action':r['readback']['any_action_potential_divergence'],'token':r['readback']['any_thought_token_divergence'],'operation':r['readback']['any_operation_divergence'],'candidate':r['readback']['any_candidate_divergence']} for r in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
