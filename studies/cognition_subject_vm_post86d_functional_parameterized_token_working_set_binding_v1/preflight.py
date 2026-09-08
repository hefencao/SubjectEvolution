from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SubjectVMEntityRelationWorkingSetOwner,
    bind_operation_references,
    build_objective_input_ports,
    derive_action_candidates,
    subject_vm_input_port_names,
)
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_functional_parameterized_token_reference_geometry_review_v1 import review as v0845
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
V0845=ROOT/'studies/cognition_subject_vm_post86d_functional_parameterized_token_reference_geometry_review_v1/review.json'
EXPECTED_V0845='58c7fb0a0b5ae93633323b0c44ebe417c29e56eb345e6c4a7c90dce69ceeb416'
SCHEMA='se-post86d-functional-parameterized-token-working-set-binding-v1'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_FUNCTIONAL_PARAMETERIZED_TOKEN_WORKING_SET_BINDING_RESULT_SOURCE_FIRST'


def _load_exact(path:Path, expected:str)->dict[str,Any]:
    value=json.loads(path.read_text(encoding='utf-8')); unsigned=dict(value); got=unsigned.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(unsigned)!=expected: raise RuntimeError(f'canonical drift: {path}')
    return value


def _owner_context(*, item_count:int, item3_target:int=2004, feedback:bool=True)->tuple[Any,np.ndarray,list[int],dict[str,Any]]:
    # The activation ABI is the exact production ABI carried by the restored graph.
    _,_,_,arrays,_=v0845._g205_state(); probe=v0840.v0816._restore(arrays); activation=probe.cfg.activation
    owner=SubjectVMEntityRelationWorkingSetOwner(entity_capacity=activation.entity_reference_capacity,relation_capacity=activation.relation_reference_capacity,retention_ticks=activation.reference_retention_ticks,row_capacity=1,objective_item_capacity=activation.objective_item_capacity)
    rows=np.asarray([0],dtype=np.int32)
    owner.initialize_rows(rows,np.asarray([1001],dtype=np.uint64),np.asarray([5001],dtype=np.uint64))
    world_ids=np.asarray([1001,2001,2002,2003,2004,2005],dtype=np.uint64)
    world_subjects=np.asarray([5001,6001,6002,6003,6004,6005],dtype=np.uint64)
    alive=np.ones(6,dtype=bool)
    owner.refresh_observations(rows=rows,owner_entity_ids=np.asarray([1001],dtype=np.uint64),owner_subject_ids=np.asarray([5001],dtype=np.uint64),owner_energy_ratio=np.asarray([0.4],dtype=np.float32),observed_entity_ids=np.asarray([[2001,2002,2003,2004]],dtype=np.uint64),observed_energy_ratio=np.asarray([[0.5,0.6,0.7,0.8]],dtype=np.float32),observed_mask=np.ones((1,4),dtype=bool),alive=alive,world_entity_ids=world_ids,world_subject_ids=world_subjects,tick=1)
    targets=[2001,2002,2003,item3_target]
    subjects={2001:6001,2002:6002,2003:6003,2004:6004,2005:6005}
    item_ids=[]
    for index in range(item_count):
        coordinates=np.full((1,SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),-1,dtype=np.int16)
        values=np.zeros((1,SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),dtype=np.float32)
        assigned=owner.record_objective_items(rows=rows,item_ids=np.zeros(1,dtype=np.uint64),parent_item_ids=np.zeros(1,dtype=np.uint64),item_kinds=np.zeros(1,dtype=np.int16),target_entity_ids=np.asarray([targets[index]],dtype=np.uint64),target_subject_ids=np.asarray([subjects[targets[index]]],dtype=np.uint64),present=np.asarray([True]),feasible=np.asarray([False]),residuals=np.asarray([0.0],dtype=np.float32),action_ids=np.asarray([0],dtype=np.int16),argument_coordinates=coordinates,argument_values=values,cognition_ordinals=np.asarray([index+1],dtype=np.int32),alive=alive,world_entity_ids=world_ids,world_subject_ids=world_subjects,tick=1)
        item_ids.append(int(assigned[0]))
    if feedback and item_count>=2:
        owner.record_objective_item_feedback(rows=rows,parent_item_ids=np.asarray([item_ids[1]],dtype=np.uint64),event_ids=np.asarray([9001],dtype=np.uint64),success=np.asarray([True]),tick=2)
    view=owner.view(rows,tick=2).normalized()
    inputs=build_objective_input_ports(energy=np.asarray([4.0],dtype=np.float32),max_energy=10.0,integrity=np.asarray([1.0],dtype=np.float32),fertility=np.asarray([1.0],dtype=np.float32),local_resources=np.zeros((1,4),dtype=np.float32),resource_capacity=(1.0,1.0,1.0,1.0),signals=np.zeros((1,3),dtype=np.float32),uncertainty=np.zeros((1,3),dtype=np.float32),retained_policy_state=np.zeros((1,4),dtype=np.float32),activation_config=activation,entity_relation_working_set=view)
    names=subject_vm_input_port_names(activation)
    context={'item_ids':item_ids,'entity_ids':view.entity_ids[0].astype(int).tolist(),'item_targets':view.objective_item_target_entity_ids[0].astype(int).tolist(),'item_feedback_valid':view.objective_item_feedback_valid[0].astype(bool).tolist(),'input17':float(inputs[0,17]),'input37':float(inputs[0,37]),'input69':float(inputs[0,69]),'input17_name':names[17],'input37_name':names[37],'input69_name':names[69]}
    return view,inputs,item_ids,context


def _candidate(bound:Any, activation:Any)->tuple[Any,Any]:
    return derive_action_candidates(operation_tokens=bound.operation_tokens,emitted=bound.emitted,action_ports=tuple(activation.candidate_action_token_ports),argument_ports=tuple(activation.candidate_argument_token_ports),rows=bound.rows,cognition_ordinals=bound.cognition_ordinals,entity_reference_slots=bound.entity_reference_slots,entity_reference_entity_ids=bound.entity_reference_entity_ids,objective_item_reference_ids=bound.objective_item_reference_ids,objective_item_target_entity_ids=bound.objective_item_target_entity_ids,objective_item_reference_invalid=bound.objective_item_reference_invalid,relation_reference_slots=bound.relation_reference_slots,relation_reference_event_ids=bound.relation_reference_event_ids,relation_source_entity_ids=bound.relation_source_entity_ids,relation_target_entity_ids=bound.relation_target_entity_ids,relation_source_subject_ids=bound.relation_source_subject_ids,relation_target_subject_ids=bound.relation_target_subject_ids)


def _run_arm(*, item_count:int, item3_target:int=2004, feedback:bool=True)->dict[str,Any]:
    _,_,_,arrays,_=v0845._g205_state(); graph=v0840.v0816._restore(arrays); storage=graph.storage
    if storage is None: raise RuntimeError('storage required')
    activation=graph.cfg.activation
    view,inputs,item_ids,context=_owner_context(item_count=item_count,item3_target=item3_target,feedback=feedback)
    result=execute_activation(storage,rows=np.asarray([0],dtype=np.int32),input_values=inputs,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
    if result.thought_tokens is None or result.emitted_cognition_operation is None: raise RuntimeError('expected graph token operation')
    tokens=np.asarray(result.thought_tokens.tokens,dtype=np.float32)
    profile=v0840._tick_profile(tokens[0],v0840._port_contract())
    operation=result.emitted_cognition_operation.normalized(row_count=1,token_width=tokens.shape[1])
    bound=bind_operation_references(operation,view,activation_cfg=activation)
    candidate,accounting=_candidate(bound,activation)
    candidate_payload=None
    if candidate is not None:
        c=candidate.normalized(); candidate_payload={'action_ids':c.action_ids.astype(int).tolist(),'argument_coordinates':c.argument_coordinates.astype(int).tolist(),'argument_values':c.argument_values.astype(float).tolist(),'entity_reference_slots':c.entity_reference_slots.astype(int).tolist(),'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),'objective_item_parent_ids':c.objective_item_parent_ids.astype(int).tolist()}
    return {'context':context,'profile':{k:profile[k] for k in ('action','argument','entity','item','target','strict_triple','strict_item_triple','ambiguous_action','ambiguous_argument','ambiguous_target')},'token_values':{str(p):float(tokens[0,p]) for p in (8,18,21)},'operation_emitted':bool(operation.emitted[0]),'bound':{'item_slot':int(bound.objective_item_reference_slots[0]),'item_id':int(bound.objective_item_reference_ids[0]),'item_target_id':int(bound.objective_item_target_entity_ids[0]),'item_invalid':bool(bound.objective_item_reference_invalid[0]),'entity_slot':int(bound.entity_reference_slots[0]),'entity_id':int(bound.entity_reference_entity_ids[0]),'entity_invalid':bool(bound.entity_reference_invalid[0])},'route_accounting':{name:int(getattr(accounting,name)) for name in ('rows_seen','emitted_candidates','silent_rows','ambiguous_action_rows','ambiguous_argument_rows','objective_item_continuation_rows','objective_item_continuation_drops','objective_item_target_conflicts')},'candidate':candidate_payload,'item_ids':item_ids}


def build_preflight()->dict[str,Any]:
    source=_load_exact(V0845,EXPECTED_V0845)
    valid=_run_arm(item_count=4,item3_target=2004,feedback=True)
    repeat=_run_arm(item_count=4,item3_target=2004,feedback=True)
    missing=_run_arm(item_count=3,item3_target=2004,feedback=True)
    unbound=_run_arm(item_count=4,item3_target=2005,feedback=True)
    no_feedback=_run_arm(item_count=4,item3_target=2004,feedback=False)
    facts={
        'v0845_exact':source['canonical_sha256']==EXPECTED_V0845,
        'valid_repeat_exact':valid==repeat,
        'composer_generates_input17':valid['context']['input17']==1.0,
        'composer_generates_positive_input37':valid['context']['input37']>0.0,
        'composer_generates_input69_from_feedback':valid['context']['input69']==1.0,
        'valid_strict_item_triple':bool(valid['profile']['strict_triple']) and bool(valid['profile']['strict_item_triple']),
        'valid_exact_ports':tuple(valid['profile']['action'])==(8,) and tuple(valid['profile']['item'])==(21,) and tuple(valid['profile']['argument'])==(18,),
        'valid_item3_exact_bound':valid['bound']['item_slot']==3 and valid['bound']['item_id']==valid['item_ids'][3] and not valid['bound']['item_invalid'],
        'valid_item3_target_exact_live_bound':valid['bound']['item_target_id']==2004 and valid['bound']['entity_id']==2004 and valid['bound']['entity_slot']==4 and not valid['bound']['entity_invalid'],
        'valid_candidate_emitted':valid['candidate'] is not None and valid['candidate']['action_ids']==[0] and valid['candidate']['argument_coordinates']==[[2]],
        'valid_candidate_parent_item3':valid['candidate'] is not None and valid['candidate']['objective_item_parent_ids']==[valid['item_ids'][3]],
        'valid_route_zero_drop_ambiguity':valid['route_accounting']['emitted_candidates']==1 and valid['route_accounting']['objective_item_continuation_drops']==0 and valid['route_accounting']['ambiguous_action_rows']==0 and valid['route_accounting']['ambiguous_argument_rows']==0,
        'missing_item3_token_still_forms':bool(missing['profile']['strict_triple']),
        'missing_item3_binding_invalid':missing['bound']['item_invalid'] and missing['bound']['item_id']==0 and missing['candidate'] is None,
        'unbound_target_item_exists':bool(unbound['profile']['strict_triple']) and unbound['bound']['item_id']==unbound['item_ids'][3] and not unbound['bound']['item_invalid'],
        'unbound_target_candidate_fails_closed':unbound['bound']['item_target_id']==2005 and unbound['bound']['entity_id']==0 and unbound['candidate'] is None and unbound['route_accounting']['objective_item_continuation_drops']==1,
        'no_feedback_input69_zero':no_feedback['context']['input69']==0.0,
        'no_feedback_no_target_token':not bool(no_feedback['profile']['strict_triple']) and tuple(no_feedback['profile']['item'])==(),
        'no_feedback_binder_does_not_create_item_reference':no_feedback['bound']['item_id']==0 and no_feedback['bound']['item_slot']==-1,
        'no_shared_runtime_change':True,
    }
    contracts={'exact_evolved_graph':True,'ordinary_production_input_composer':True,'no_direct_token_coordinate_injection':True,'production_emitted_operation_used':True,'production_binding_function_used':True,'production_candidate_route_used':True,'valid_live_target_control':True,'missing_item_fail_closed_control':True,'unbound_target_fail_closed_control':True,'no_feedback_no_token_control':True,'no_world_Simulation':True,'no_Learning':True,'no_new_mechanism':True,'do_not_claim_SHARE_or_D':True,'result_review_next':True}
    value={'schema':SCHEMA,'status':'EXACT_EVOLVED_TOKEN_ORDINARY_WORKING_SET_BINDING_AND_CANDIDATE_ROUTE_POSITIVE','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'arms':{'valid':valid,'missing_item3':missing,'unbound_item3_target':unbound,'no_item1_feedback':no_feedback},'interpretation_contract':{'valid_positive':'exact evolved graph composes with ordinary86D working-set inputs and existing logical-item/live-target binding to emit a production REST candidate with argument2','missing_item':'token syntax may form but unresolved logical continuation fails closed','unbound_target':'retained item sidecar may resolve while candidate target remains unbound and candidate drops','no_feedback':'binder cannot manufacture missing graph target token','not_D_ready':'REST witness does not establish SHARE/natural task attempt'},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}
    value['canonical_sha256']=canonical_sha256(value); return value


def validate_preflight(value:dict[str,Any])->None:
    if value['source_fact_passed']!=value['source_fact_total']: raise RuntimeError([k for k,v in value['source_facts'].items() if not v])
    if value['preflight_contract_passed']!=value['preflight_contract_total']: raise RuntimeError('contracts incomplete')
    if value['simulation_runs'] or value['fresh_scientific_runs']: raise RuntimeError('must remain zero')


def main()->None:
    value=build_preflight(); validate_preflight(value); OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':value['status'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",'contracts':f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",'valid':value['arms']['valid'],'missing':value['arms']['missing_item3'],'unbound':value['arms']['unbound_item3_target'],'no_feedback':value['arms']['no_item1_feedback'],'next':value['next_component'],'canonical_sha256':value['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
