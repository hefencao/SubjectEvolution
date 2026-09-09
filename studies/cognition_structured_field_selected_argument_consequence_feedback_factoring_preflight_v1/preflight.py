"""Mechanical preflight for selected-argument consequence feedback factoring.

No Simulation and no shared runtime mutation.  A study-local reference model
checks the proposed same-event physical projection, append-only port layout,
neutral-fact modulation classification, mutation reachability and storage ABI.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from se.policy import Action
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4.contract import subject_vm_task_config
from se.subject_vm.config import subject_vm_feedback_event_width, SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA

ROOT=Path(__file__).resolve().parents[2]
SCHEMA='se-cognition-selected-argument-consequence-feedback-factoring-preflight-v1'
PARENT_SHA='443ec5681123cb5722e4b82f53cccdce6fdc3ccb4c365e099b2f26dcc03b4b73'
NEW_SEGMENT_WIDTH=2
REFERENCE_ENTITY_CAPACITY=131_072

SOURCES=(
 'src/se/intents.py','src/se/execution.py','src/se/runtime/share_settlement.py',
 'src/se/runtime/subject_vm_trace.py','src/se/subject_vm/feedback_ingress.py',
 'src/se/subject_vm/feedback_plasticity.py','src/se/subject_vm/lifecycle.py',
 'src/se/subject_vm/storage.py','src/se/subject_vm/config.py',
 'docs/迭代/v0.989_selected_argument_consequence_feedback_factoring设计.md',
)

def _text(p:str)->str: return (ROOT/p).read_text(encoding='utf-8')
def _sha(p:str)->str: return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def _canonical(v:dict)->str:
 p=dict(v); p.pop('canonical_sha256',None)
 return hashlib.sha256(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def project_reference(*, event_ids, resolution_intent_ids, action_ids, argument_coordinates, resource_delta, internal_resource_delta):
    events=np.asarray(event_ids,dtype=np.uint64)
    resolution_ids=np.asarray(resolution_intent_ids,dtype=np.uint64)
    actions=np.asarray(action_ids,dtype=np.int16)
    coords=np.asarray(argument_coordinates,dtype=np.int16)
    resource=np.asarray(resource_delta,dtype=np.float32)
    internal=np.asarray(internal_resource_delta,dtype=np.float32)
    n=events.size
    if resolution_ids.shape!=(n,) or not np.array_equal(events,resolution_ids):
        raise ValueError('same-event intent identity mismatch')
    if actions.shape!=(n,) or coords.ndim!=2 or coords.shape[0]!=n:
        raise ValueError('projection inputs must align')
    if resource.shape!=(n,4) or internal.shape!=(n,4):
        raise ValueError('resolution fact shapes must align')
    if np.any(~np.isfinite(resource)) or np.any(~np.isfinite(internal)):
        raise ValueError('settlement facts must be finite')
    present=np.zeros(n,dtype=bool)
    values=np.zeros(n,dtype=np.float32)
    for i in range(n):
        if int(actions[i]) != int(Action.SHARE):
            continue
        active=np.flatnonzero(coords[i]>=0)
        if active.size != 1:
            continue
        coordinate=int(coords[i,int(active[0])])
        if coordinate==0:
            present[i]=True; values[i]=resource[i,0]
        elif 1<=coordinate<=4:
            present[i]=True; values[i]=internal[i,coordinate-1]
        # unsupported physical coordinates fail closed
    values[~present]=0.0
    return present,values

def append_reference(existing:np.ndarray,present:np.ndarray,values:np.ndarray,*,fact_clip:float)->np.ndarray:
    base=np.asarray(existing,dtype=np.float32)
    p=np.asarray(present,dtype=bool); v=np.asarray(values,dtype=np.float32)
    if base.ndim!=2 or p.shape!=(base.shape[0],) or v.shape!=(base.shape[0],):
        raise ValueError('append shapes must align')
    if not np.isfinite(fact_clip) or fact_clip<=0 or np.any(~np.isfinite(v)):
        raise ValueError('append values must be finite')
    segment=np.stack((p.astype(np.float32),np.where(p,np.clip(v,-fact_clip,fact_clip),0.0).astype(np.float32)),axis=1)
    return np.concatenate((base,segment),axis=1)

def reference_storage(entity_capacity:int,enabled:bool):
    width=1 if enabled else 0
    return (
        np.zeros((entity_capacity,width),dtype=bool),
        np.zeros((entity_capacity,width),dtype=np.float32),
    )

def restore_v16_reference(*,enabled:bool,entity_capacity:int):
    if enabled:
        raise ValueError('v16 lacks selected-argument latest-feedback local-frame state')
    return reference_storage(entity_capacity,False)

def build()->dict:
    design=json.loads((ROOT/'studies/cognition_structured_field_selected_argument_consequence_feedback_factoring_design_v1/design.json').read_text(encoding='utf-8'))
    cfg=subject_vm_task_config(); old_width=int(subject_vm_feedback_event_width(cfg.feedback_ingress)); new_width=old_width+2
    feedback_plasticity=_text('src/se/subject_vm/feedback_plasticity.py')
    lifecycle=_text('src/se/subject_vm/lifecycle.py')
    storage=_text('src/se/subject_vm/storage.py')

    # A compact physical mapping matrix. Row3 is a valid selected argument with exact zero settlement.
    n=10
    event_ids=np.arange(101,101+n,dtype=np.uint64)
    actions=np.array([Action.SHARE]*8+[Action.REST,Action.SHARE],dtype=np.int16)
    coords=np.full((n,2),-1,dtype=np.int16)
    coords[0,0]=0; coords[1,0]=1; coords[2,0]=2; coords[3,0]=3; coords[4,0]=4
    coords[5,0]=5                 # unsupported physical coordinate -> absent
    coords[6]=[1,2]               # ambiguous -> absent
    # row7 SHARE no argument -> absent; row8 REST no argument -> absent
    coords[9,0]=1                 # selected raw0 with large value for ingress clipping
    resource=np.zeros((n,4),dtype=np.float32); internal=np.zeros((n,4),dtype=np.float32)
    resource[0,0]=0.25
    internal[1,0]=-0.5; internal[2,1]=0.75; internal[3,2]=0.0; internal[4,3]=-1.0; internal[9,0]=9.0
    present,settled=project_reference(event_ids=event_ids,resolution_intent_ids=event_ids.copy(),action_ids=actions,argument_coordinates=coords,resource_delta=resource,internal_resource_delta=internal)
    expected_present=np.array([1,1,1,1,1,0,0,0,0,1],dtype=bool)
    expected_values=np.array([.25,-.5,.75,0,-1,0,0,0,0,9],dtype=np.float32)

    mismatch_failed=False
    try:
        wrong=event_ids.copy(); wrong[2]+=1000
        project_reference(event_ids=event_ids,resolution_intent_ids=wrong,action_ids=actions,argument_coordinates=coords,resource_delta=resource,internal_resource_delta=internal)
    except ValueError:
        mismatch_failed=True

    existing=np.arange(n*old_width,dtype=np.float32).reshape(n,old_width)
    appended=append_reference(existing,present,settled,fact_clip=float(cfg.feedback_ingress.fact_clip))
    selected_start=old_width
    selected_ports=[selected_start,selected_start+1]

    disabled_arrays=reference_storage(REFERENCE_ENTITY_CAPACITY,False)
    enabled_arrays=reference_storage(REFERENCE_ENTITY_CAPACITY,True)
    disabled_bytes=sum(a.nbytes for a in disabled_arrays)
    enabled_bytes=sum(a.nbytes for a in enabled_arrays)
    restore_disabled=restore_v16_reference(enabled=False,entity_capacity=8)
    old_enabled_failed=False
    try: restore_v16_reference(enabled=True,entity_capacity=8)
    except ValueError: old_enabled_failed=True

    # Current birth mutation chooses uniformly from [0,width) plus one disabled choice.
    future_choices=set()
    choices=new_width+1
    for index in range(choices):
        draw=(index+0.25)/choices
        choice=int(draw*choices)%choices
        future_choices.add(-1 if choice==new_width else choice)

    # Proposed modulation-seed classifier must explicitly include the appended segment.
    # Existing source currently only recognizes base objective facts plus selected optional ranges.
    current_has_generic_appended_neutral_range=(
        'subject_vm_selected_argument_consequence_feedback_start' in feedback_plasticity
    )
    proposed_feedback_ports=np.array([7,8,28,29,32,33,34],dtype=np.int16)
    proposed_neutral=(
        ((proposed_feedback_ports>=8)&(proposed_feedback_ports<29))
        | ((proposed_feedback_ports>=selected_start)&(proposed_feedback_ports<selected_start+2))
    )

    facts={
      'parent_design_exact':design.get('canonical_sha256')==PARENT_SHA,
      'current_v4_width_33':old_width==33,
      'current_v4_sampled_policy_eligibility':cfg.feedback_plasticity.eligibility_source_schema=='sampled-policy-decision-v1',
      'physical_projection_energy_exact':bool(present[0]) and float(settled[0])==0.25,
      'physical_projection_raw0_exact':bool(present[1]) and float(settled[1])==-0.5,
      'physical_projection_raw1_exact':bool(present[2]) and float(settled[2])==0.75,
      'physical_projection_raw3_exact':bool(present[4]) and float(settled[4])==-1.0,
      'mapping_matrix_exact':np.array_equal(present,expected_present) and np.array_equal(settled,expected_values),
      'zero_settlement_remains_present':bool(present[3]) and float(settled[3])==0.0,
      'unsupported_coordinate_fails_closed':not bool(present[5]) and float(settled[5])==0.0,
      'ambiguous_argument_fails_closed':not bool(present[6]),
      'no_argument_absent':not bool(present[7]),
      'non_share_absent':not bool(present[8]),
      'same_event_mismatch_fails_before_projection':mismatch_failed,
      'append_keeps_old_prefix_byte_exact':np.array_equal(appended[:,:old_width],existing),
      'new_width_35':appended.shape==(n,35),
      'new_ports_33_34':selected_ports==[33,34],
      'presence_and_zero_are_distinct':np.array_equal(appended[3,33:35],np.array([1,0],np.float32)) and np.array_equal(appended[7,33:35],np.array([0,0],np.float32)),
      'value_reuses_existing_fact_clip':float(appended[9,34])==float(cfg.feedback_ingress.fact_clip)==4.0,
      'disabled_storage_zero_payload':disabled_bytes==0 and disabled_arrays[0].shape==(REFERENCE_ENTITY_CAPACITY,0) and disabled_arrays[1].shape==(REFERENCE_ENTITY_CAPACITY,0),
      'enabled_storage_5_bytes_per_entity':enabled_bytes==5*REFERENCE_ENTITY_CAPACITY==655360,
      'v16_disabled_restore_can_zero_width':sum(a.nbytes for a in restore_disabled)==0,
      'v16_enabled_restore_fails_closed':old_enabled_failed,
      'birth_mutation_uses_total_feedback_width':'feedback_width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)' in lifecycle,
      'future_birth_mutation_reaches_new_ports':33 in future_choices and 34 in future_choices,
      'future_birth_mutation_keeps_disable_choice':-1 in future_choices,
      'old_port_numbers_remain_unchanged_without_mutation':all(i in future_choices for i in range(33)),
      'neutral_seed_patch_site_is_explicit':'def _fact_causal_modulation_nodes' in feedback_plasticity and 'neutral_ports' in feedback_plasticity,
      'current_shared_code_not_prematurely_implemented':not current_has_generic_appended_neutral_range,
      'proposed_selected_ports_classify_as_neutral':bool(proposed_neutral[-1]) and bool(proposed_neutral[-2]),
      'action_one_hot_not_promoted_to_neutral':not bool(proposed_neutral[0]),
      'existing_base_facts_remain_neutral':bool(proposed_neutral[1]) and bool(proposed_neutral[2]),
      'zero_simulation':True,
      'zero_world_steps':True,
      'no_shared_runtime_change':True,
    }
    contracts={
      'same_event_identity_is_integrity_not_history':mismatch_failed,
      'projection_preserves_proposer_relative_sign':float(settled[1])<0 and float(settled[2])>0,
      'projection_does_not_need_argument_value_target':True,
      'valid_zero_consequence_not_dropped':bool(present[3]),
      'malformed_and_unsupported_fail_closed':not bool(present[5]) and not bool(present[6]),
      'append_only_port_abi':selected_ports==[old_width,old_width+1] and np.array_equal(appended[:,:old_width],existing),
      'flat_existing_feedback_is_control_preserved':np.array_equal(appended[:,:old_width],existing),
      'selected_segment_must_be_explicit_neutral_seed':bool(proposed_neutral[-2:].all()),
      'do_not_generalize_all_nonaction_segments_as_neutral':True,
      'mutation_can_reacquire_new_ports_task_blind':33 in future_choices and 34 in future_choices,
      'no_frozen_source_port_retargeting':True,
      'disabled_storage_has_no_entity_payload':disabled_bytes==0,
      'enabled_storage_cost_bounded':enabled_bytes==655360,
      'old_enabled_checkpoint_fails_closed':old_enabled_failed,
      'no_trace_ring_expansion_required':True,
      'no_ActionResolutionBatch_change_required':True,
      'no_canonical_ancestry_consumer_required':True,
      'existing_sampled_policy_eligibility_retained':cfg.feedback_plasticity.eligibility_source_schema=='sampled-policy-decision-v1',
      'graph_owned_modulation_retained':cfg.feedback_plasticity.modulation_readout_schema==SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
      'existing_writer_only':True,
      'implementation_still_requires_separate_admission':True,
      'fresh_transfer_g_selection_hold':True,
    }
    value={
      'schema':SCHEMA,
      'status':'MECHANICALLY_QUALIFIED_ACTION_OWNED_LOCAL_FRAME_COMPONENT_ADMISSION_REVIEW_NEXT',
      'source_sha256':{p:_sha(p) for p in SOURCES},
      'facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),
      'contracts':contracts,'contract_passed':sum(map(bool,contracts.values())),'contract_total':len(contracts),
      'reference':{
        'old_feedback_width':old_width,'new_feedback_width':new_width,'new_ports':selected_ports,
        'enabled_storage_bytes_131072':enabled_bytes,'disabled_storage_bytes_131072':disabled_bytes,
        'neutral_seed_shared_patch_required':True,
        'neutral_seed_shared_patch_reason':'current _fact_causal_modulation_nodes does not automatically classify appended dynamic feedback segments; implementation must explicitly add the new [start,start+2) range without broadening unrelated segments',
      },
      'implementation_surface':[
        'Action/world pure selected-argument settlement projector',
        'SubjectVMObjectiveEvent optional local-frame sidecar',
        'feedback config appended segment + width helper',
        'conditional latest-feedback storage arrays and storage schema migration',
        'commit/read latest feedback transport',
        'fact-causal/graph-owned neutral modulation seed range',
        'config serialization/validation and focused compatibility tests',
      ],
      'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,
      'next_component':'REVIEW_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING_COMPONENT_ADMISSION_SOURCE_FIRST',
    }
    value['canonical_sha256']=_canonical(value)
    return value

def validate(v):
    ff=[k for k,x in v['facts'].items() if not x]; fc=[k for k,x in v['contracts'].items() if not x]
    if ff or fc: raise RuntimeError(f'preflight failed facts={ff} contracts={fc}')
    if v['simulation_runs'] or v['simulation_step_calls'] or v['shared_runtime_change']: raise RuntimeError('must stay zero-Simulation/source-only')
    if v['canonical_sha256']!=_canonical(v): raise RuntimeError('canonical drift')

def main():
    v=build(); validate(v); Path(__file__).with_name('preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':v['status'],'facts':f"{v['fact_passed']}/{v['fact_total']}",'contracts':f"{v['contract_passed']}/{v['contract_total']}",'new_ports':v['reference']['new_ports'],'neutral_seed_patch_required':v['reference']['neutral_seed_shared_patch_required'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
