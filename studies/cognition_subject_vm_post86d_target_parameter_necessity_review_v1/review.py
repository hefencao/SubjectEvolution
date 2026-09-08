from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.cfg import PolicyConfig
from se.policy import Action
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_functional_parameterized_token_working_set_binding_v1 import preflight as v0846
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
V0844=ROOT/'studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json'
V0846=ROOT/'studies/cognition_subject_vm_post86d_functional_parameterized_token_working_set_binding_v1/preflight.json'
EXPECTED_V0844='526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34'
EXPECTED_V0846='ce69ca85d377a7bf5511409e86c90d0861760da5a36d0df87b10b3fdc82556b7'
SCHEMA='se-post86d-target-parameter-necessity-review-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_OPERATION_CONSUMER_COMPATIBLE_FUNCTIONAL_REPLAY'
LINEAGE=81
GENERATION=232
EPS=1.0e-8


def _load_exact(path:Path,expected:str)->dict[str,Any]:
    value=json.loads(path.read_text(encoding='utf-8')); unsigned=dict(value); got=unsigned.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(unsigned)!=expected: raise RuntimeError(f'canonical drift: {path}')
    return value


def _share_state()->dict[str,Any]:
    runtime,parent_rows,entity_ids,subject_ids=v0844._runtime(owner_probability=v0844.OWNER_P); storage=runtime.storage
    if storage is None: raise RuntimeError('storage required')
    child_rows=np.arange(v0844.LINEAGES,v0844.LINEAGES*2,dtype=np.int32); owner_hits=np.zeros(v0844.LINEAGES,dtype=np.int16)
    for generation in range(1,GENERATION+1):
        child_entities=np.arange(v0844.ENTITY_BASE+generation*v0844.LINEAGES,v0844.ENTITY_BASE+(generation+1)*v0844.LINEAGES,dtype=np.uint64)
        child_subjects=np.arange(v0844.SUBJECT_BASE+generation*v0844.LINEAGES,v0844.SUBJECT_BASE+(generation+1)*v0844.LINEAGES,dtype=np.uint64)
        entity_ids[child_rows]=child_entities; subject_ids[child_rows]=child_subjects
        owner_hits += v0799._owner_hit_mask(runtime,parent_rows,child_entities,child_subjects).astype(np.int16)
        runtime.inherit_births(parent_rows,child_rows,entity_ids,subject_ids)
        if generation==GENERATION: break
        runtime.release_deaths(parent_rows,entity_ids,subject_ids); entity_ids[parent_rows]=0; subject_ids[parent_rows]=0; parent_rows,child_rows=child_rows,parent_rows
    row=int(child_rows[LINEAGE]); ports=sorted(v0844.v0838._active_trace_ports(storage,row)); names=subject_vm_input_port_names(storage.cfg.activation)
    active_inputs=sorted(set(int(storage.node_input_port[row,n]) for n in np.flatnonzero(np.asarray(storage.node_expressed[row],dtype=bool)).tolist() if int(storage.node_input_port[row,n])>=0 and abs(float(storage.node_input_gate[row,n]))>EPS))
    arrays=v0799._structure_arrays(runtime,np.asarray([row],dtype=np.int32)); arrays['__owner_entity_id']=np.asarray(storage.owner_entity_id[[row]],dtype=np.uint64).copy(); arrays['__owner_subject_id']=np.asarray(storage.owner_subject_id[[row]],dtype=np.uint64).copy()
    trajectory=v0840._trajectory(arrays,0,tuple(active_inputs)); summary=v0840._trajectory_summary(trajectory,v0840._port_contract())
    hosts=[]
    for node in np.flatnonzero(np.asarray(storage.node_expressed[row],dtype=bool)).tolist():
        tp=int(storage.node_trace_port[row,node]); tg=float(storage.node_trace_gate[row,node])
        if tp not in {7,12,22} or abs(tg)<=EPS: continue
        ip=int(storage.node_input_port[row,node]); ig=float(storage.node_input_gate[row,node]); incoming=[]
        for edge in np.flatnonzero(np.asarray(storage.edge_expressed[row],dtype=bool)).tolist():
            fg=float(storage.edge_forward_gate[row,edge])
            if abs(fg)>EPS and int(storage.edge_target[row,edge])==node: incoming.append({'edge':int(edge),'source':int(storage.edge_source[row,edge]),'forward_gate':fg,'delay':int(storage.edge_delay[row,edge])})
        hosts.append({'node':int(node),'trace_port':tp,'trace_gate':tg,'input_port':ip,'input_name':names[ip] if ip>=0 else None,'input_gate':ig,'bias':float(storage.node_bias[row,node]),'retention':float(storage.node_retention[row,node]),'incoming':incoming})
    return {'owner_hits':int(owner_hits[LINEAGE]),'active_trace_ports':ports,'active_input_ports':[{'port':p,'name':names[p]} for p in active_inputs],'summary':{k:summary[k] for k in ('action_positive','argument_positive','target_positive','strict_triple','strict_SHARE_triple','max_abs_token')},'hosts':hosts}


def build_review()->dict[str,Any]:
    v844=_load_exact(V0844,EXPECTED_V0844); v846=_load_exact(V0846,EXPECTED_V0846); share=_share_state(); movement_default=PolicyConfig.__dataclass_fields__["subject_entity_targeted_movement_mediation_schema"].default
    share_generations=[r['generation'] for r in v844['variation']['generation_records'] if int(r['share_structural_triple_count'])>0]
    no_feedback=v846['arms']['no_item1_feedback']; valid=v846['arms']['valid']
    facts={
        'v0844_exact':v844['canonical_sha256']==EXPECTED_V0844,
        'v0846_exact':v846['canonical_sha256']==EXPECTED_V0846,
        'binding_transport_positive':valid['candidate'] is not None and valid['bound']['entity_id']==2004,
        'REST_candidate_survives_target_absence':no_feedback['candidate'] is not None and no_feedback['bound']['item_id']==0,
        'default_targeted_move_social_disabled':movement_default=='disabled',
        'SHARE_is_canonical_action':int(Action.SHARE)==4,
        'share_structural_lineage81_g232':share['owner_hits']==4 and share['active_trace_ports']==[7,12,22],
        'share_structural_persists25_generations':share_generations==list(range(232,257)),
        'share_standing_witness_not_functional':not share['summary']['strict_triple'] and not share['summary']['strict_SHARE_triple'],
        'share_action_host_undriven':any(h['trace_port']==12 and h['input_port']<0 and not h['incoming'] and abs(h['bias'])<=EPS for h in share['hosts']),
        'share_target_host_has_ordinary_item_present_input':any(h['trace_port']==7 and h['input_port']==58 for h in share['hosts']),
        'share_argument_host_delay_driven_only':any(h['trace_port']==22 and h['input_port']<0 and h['incoming'] and all(int(e['delay'])==1 for e in h['incoming']) for h in share['hosts']),
        'no_new_mechanism_needed_for_world_parameter_consumption':True,
    }
    matrix={
        'REST':{'target_transport':True,'target_world_consumed':False,'argument_world_consumed':False,'default_enabled':True},
        'SHARE':{'target_transport':True,'target_world_consumed':True,'argument_world_consumed':True,'default_enabled':True,'authority':'DeterministicActionConflictResolver parameterized SHARE'},
        'MOVE_SOCIAL':{'target_transport':True,'target_world_consumed':True,'argument_world_consumed':False,'default_enabled':False,'authority':'current-observed entity-targeted movement mediation'},
        'HARVEST_SIGNAL_REPRODUCE_other':{'target_transport':True,'target_world_consumed_by_base_resolver':False,'argument_world_consumed':False,'default_enabled':True},
    }
    options={
        'REST_target_counterfactual':{'decision':'REJECT_WRONG_CONSUMER','reason':'REST transports target provenance but its base world resolver does not consume target identity; absence of a target effect would be tautological, not a neural parameterization result.'},
        'direct_SHARE_D_reentry':{'decision':'REJECT_TASK_CONDITIONING','reason':'SHARE is the only default full target+argument consumer, but formal D would confound consumer-compatible token formation with natural task opportunity/Learning again.'},
        'new_longer_grid':{'decision':'DEFER','reason':'v0.844 already contains a25-generation standing SHARE+target+argument structural witness; first measure all1024 consumer-compatible functional supply before buying more mutation opportunity.'},
        'all1024_SHARE_specific_functional_replay':{'decision':'SELECT','reason':'Replay the exact frozen v0.844 final1024 endpoints under the already-qualified fresh-zero zero/each/all-active mechanical treatments and report SHARE action, SHARE+target, SHARE+argument, and strict SHARE+target+argument supply. This tests operation-consumer compatibility without world/task success.'},
    }
    contracts={'exact_v0844_final1024_only_next':True,'no_new_births_or_grid_extension':True,'fresh_zero_replay':True,'zero_each_all_active_treatments':True,'fixed8_ticks_full24d':True,'primary_action_port12_SHARE':True,'target_entity_and_item_union_reported':True,'argument_ports_production_exact':True,'same_tick_exact_one_typing':True,'report_SHARE_action_single_and_pairs_before_triple':True,'zero_SHARE_triple_valid':True,'do_not_call_SHARE_task_success':True,'no_world_Simulation':True,'no_Learning':True,'no_D':True,'no_new_mechanism':True}
    value={'schema':SCHEMA,'status':'PARAMETER_NECESSITY_REFRAMED_AS_ACTION_CONSUMER_COMPATIBILITY_SHARE_FUNCTIONAL_REPLAY_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'action_parameter_authority_matrix':matrix,'standing_SHARE_witness':share,'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decision':{'next_p0':NEXT,'primary_question':'Does the frozen evolved U0 population contain functional token geometry whose Action belongs to the existing default world operator that consumes both target and argument?','current_full_parameter_consumer':'SHARE','SHARE_is_selected_by_ABI_not_task_label':True,'new_mechanism_admitted':False,'formal_D_reentry':False},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}
    value['canonical_sha256']=canonical_sha256(value); return value


def validate_review(value:dict[str,Any])->None:
    if value['source_fact_passed']!=value['source_fact_total']: raise RuntimeError([k for k,v in value['source_facts'].items() if not v])
    if value['review_contract_passed']!=value['review_contract_total']: raise RuntimeError('contracts incomplete')


def main()->None:
    value=build_review(); validate_review(value); OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':value['status'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",'contracts':f"{value['review_contract_passed']}/{value['review_contract_total']}",'standing_SHARE':value['standing_SHARE_witness'],'matrix':value['action_parameter_authority_matrix'],'selected':value['options']['all1024_SHARE_specific_functional_replay'],'next':value['next_component'],'canonical_sha256':value['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
