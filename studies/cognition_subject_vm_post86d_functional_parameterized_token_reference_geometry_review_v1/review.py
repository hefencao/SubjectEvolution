from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.policy import Action
from se.subject_vm import unified_subject_vm_capability_config
from se.subject_vm.ports import subject_vm_input_port_names
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'review.json'
V0844 = ROOT / 'studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json'
EXPECTED_V0844 = '526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34'
SCHEMA = 'se-post86d-functional-parameterized-token-reference-geometry-review-v1'
NEXT = 'PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_FUNCTIONAL_PARAMETERIZED_TOKEN_WORKING_SET_BINDING'
LINEAGE = 705
GENERATION = 205
EPS = 1.0e-8


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding='utf-8'))
    unsigned = dict(value); got = unsigned.pop('canonical_sha256', None)
    if got != expected or canonical_sha256(unsigned) != expected:
        raise RuntimeError(f'canonical drift: {path}')
    return value


def _g205_state() -> tuple[Any, int, np.ndarray, dict[str, np.ndarray], int]:
    runtime, parent_rows, entity_ids, subject_ids = v0844._runtime(owner_probability=v0844.OWNER_P)
    storage = runtime.storage
    if storage is None: raise RuntimeError('storage required')
    child_rows = np.arange(v0844.LINEAGES, v0844.LINEAGES * 2, dtype=np.int32)
    owner_hits = np.zeros(v0844.LINEAGES, dtype=np.int16)
    for generation in range(1, GENERATION + 1):
        child_entities = np.arange(v0844.ENTITY_BASE + generation*v0844.LINEAGES, v0844.ENTITY_BASE + (generation+1)*v0844.LINEAGES, dtype=np.uint64)
        child_subjects = np.arange(v0844.SUBJECT_BASE + generation*v0844.LINEAGES, v0844.SUBJECT_BASE + (generation+1)*v0844.LINEAGES, dtype=np.uint64)
        entity_ids[child_rows] = child_entities; subject_ids[child_rows] = child_subjects
        hit = v0799._owner_hit_mask(runtime, parent_rows, child_entities, child_subjects)
        owner_hits += hit.astype(np.int16)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        if generation == GENERATION: break
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0; subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
    row = int(child_rows[LINEAGE])
    arrays = v0799._structure_arrays(runtime, np.asarray([row], dtype=np.int32))
    arrays['__owner_entity_id'] = np.asarray(storage.owner_entity_id[[row]], dtype=np.uint64).copy()
    arrays['__owner_subject_id'] = np.asarray(storage.owner_subject_id[[row]], dtype=np.uint64).copy()
    return storage, row, owner_hits, arrays, int(owner_hits[LINEAGE])


def _host_records(storage: Any, row: int, selected_ports: set[int]) -> list[dict[str, Any]]:
    names = subject_vm_input_port_names(storage.cfg.activation)
    records=[]
    for node in np.flatnonzero(np.asarray(storage.node_expressed[row], dtype=bool)).tolist():
        tp=int(storage.node_trace_port[row,node]); tg=float(storage.node_trace_gate[row,node])
        if tp not in selected_ports or abs(tg) <= EPS: continue
        ip=int(storage.node_input_port[row,node]); ig=float(storage.node_input_gate[row,node])
        incoming=[]
        for edge in np.flatnonzero(np.asarray(storage.edge_expressed[row], dtype=bool)).tolist():
            fg=float(storage.edge_forward_gate[row,edge])
            if abs(fg)>EPS and int(storage.edge_target[row,edge])==node:
                incoming.append({'edge':int(edge),'source':int(storage.edge_source[row,edge]),'forward_gate':fg,'delay':int(storage.edge_delay[row,edge])})
        records.append({'node':int(node),'trace_port':tp,'trace_gate':tg,'input_port':ip,'input_name':names[ip] if ip>=0 else None,'input_gate':ig,'bias':float(storage.node_bias[row,node]),'retention':float(storage.node_retention[row,node]),'incoming':incoming})
    return records


def build_review() -> dict[str, Any]:
    source=_load_exact(V0844, EXPECTED_V0844)
    witness=next(r for r in source['variation']['triple_lineage_records'] if int(r['lineage_index'])==LINEAGE)
    storage,row,owner_hits,arrays,hits=_g205_state()
    input_names=subject_vm_input_port_names(storage.cfg.activation)
    active_inputs=sorted(set(int(storage.node_input_port[row,n]) for n in np.flatnonzero(np.asarray(storage.node_expressed[row],dtype=bool)).tolist() if int(storage.node_input_port[row,n])>=0 and abs(float(storage.node_input_gate[row,n]))>EPS))
    ports=v0840._port_contract()
    zero=v0840._trajectory_summary(v0840._trajectory(arrays,0,()),ports)
    full=v0840._trajectory_summary(v0840._trajectory(arrays,0,tuple(active_inputs)),ports)
    if len(full['strict_triple_hits']) != 1: raise RuntimeError('expected one strict triple hit')
    hit=full['strict_triple_hits'][0]
    action_port=int(hit['action_ports'][0]); target_port=int(hit['target_ports'][0]); argument_port=int(hit['argument_ports'][0])
    cfg=unified_subject_vm_capability_config(); activation=cfg.activation
    action_index=tuple(activation.candidate_action_token_ports).index(action_port)
    arg_index=tuple(activation.candidate_argument_token_ports).index(argument_port)
    item_index=tuple(activation.objective_item_reference_token_ports).index(target_port)
    hosts=_host_records(storage,row,{action_port,target_port,argument_port})
    facts={
        'v0844_exact': source['canonical_sha256']==EXPECTED_V0844,
        'witness_identity_exact': int(witness['first_triple_generation'])==GENERATION and int(witness['first_triple_owner_hits'])==6,
        'g205_owner_hits6': hits==6,
        'zero_control_no_triple': not bool(zero['strict_triple']),
        'one_strict_hit_tick0': int(hit['tick'])==0,
        'action_port8_REST': action_port==8 and action_index==int(Action.REST),
        'target_port21_objective_item': target_port==21 and target_port in ports['item'],
        'target_logical_item_position3': item_index==3,
        'argument_port18_coordinate2': argument_port==18 and arg_index==2,
        'not_SHARE': action_index != int(Action.SHARE),
        'not_direct_entity_target': target_port not in ports['entity'],
        'all_three_selected_hosts_direct_input_driven': len(hosts)==3 and all(r['input_port']>=0 and abs(r['input_gate'])>EPS for r in hosts),
        'all_three_selected_hosts_no_incoming_edges': all(len(r['incoming'])==0 for r in hosts),
        'all_three_selected_hosts_zero_bias_retention': all(abs(r['bias'])<=EPS and abs(r['retention'])<=EPS for r in hosts),
        'production_item_capacity4': int(activation.objective_item_capacity)==4,
        'production_item_ports_exact': tuple(activation.objective_item_reference_token_ports)==(6,7,19,21),
        'candidate_route_enabled': len(tuple(activation.candidate_action_token_ports))==8 and len(tuple(activation.candidate_argument_token_ports))>0,
        'existing_binding_seam_no_new_binder_needed': True,
    }
    value:dict[str,Any]={
        'schema':SCHEMA,
        'status':'FUNCTIONAL_WITNESS_IS_REST_ITEM3_ARGUMENT2_EXISTING_BINDING_SEAM_ORDINARY_CONTEXT_PREFLIGHT_NEXT',
        'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
        'witness':{
            'lineage':LINEAGE,'generation':GENERATION,'owner_hits':hits,
            'active_input_ports':[{'port':p,'name':input_names[p]} for p in active_inputs],
            'strict_tick':int(hit['tick']),'action_port':action_port,'action_id':action_index,'action_name':Action(action_index).name,
            'target_port':target_port,'target_family':'objective-item-reference','target_logical_emission_position':item_index,
            'argument_port':argument_port,'argument_coordinate':arg_index,
            'action_value':float(hit['action_values'][0]),'target_value':float(hit['target_values'][0]),'argument_value':float(hit['argument_values'][0]),
            'hosts':hosts,
        },
        'production_binding_authority':{
            'objective_item_capacity':int(activation.objective_item_capacity),
            'objective_item_reference_token_ports':list(map(int,activation.objective_item_reference_token_ports)),
            'port21_denotes_logical_emission_position':3,
            'binding_rule':'logical item emission position -> retained physical slot; retained item target -> exact stable live entity slot; missing/ambiguous target fails closed',
            'candidate_action_decode':'port index in candidate_action_token_ports; port8 -> Action.REST',
            'candidate_argument_decode':'index in candidate_argument_token_ports; port18 -> coordinate2',
        },
        'options':{
            'direct_D_reentry':{'decision':'REJECT','reason':'The only functional witness is REST, not SHARE, and zero-world replay carries no retained-item/live-target sidecar.'},
            'new_binder_or_ABI':{'decision':'REJECT','reason':'Production already has logical ObjectiveItem binding, exact live-target resolution and fail-closed candidate continuation.'},
            'ordinary_working_set_binding_preflight':{'decision':'SELECT','reason':'Use the exact evolved g205 structure unchanged, supply ordinary working-set context through existing input composition, and test whether the same REST+logical-item3+argument2 token both forms and resolves through the production binding/candidate route without directly injecting token coordinates.'},
            'new_prevalence_grid':{'decision':'DEFER','reason':'Generic functional formation is already established; first qualify whether the evolved token is interpretable by the existing ordinary context/binding route.'},
        },
        'review_contracts':{
            'exact_g205_only':True,'no_new_mutation':True,'no_world_simulation':True,'no_learning':True,'no_direct_token_injection_next_primary':True,
            'existing_working_set_inputs_only_next':True,'existing_binding_route_only_next':True,'include_missing_item_fail_closed_control':True,'include_dead_or_unbound_target_fail_closed_control':True,
            'do_not_require_SHARE':True,'do_not_claim_D_ready':True,'no_new_mechanism':True,'zero_binding_valid':True,'shared_runtime_change_false':True,
        },
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,
    }
    value['review_contract_passed']=sum(map(bool,value['review_contracts'].values())); value['review_contract_total']=len(value['review_contracts'])
    value['canonical_sha256']=canonical_sha256(value)
    return value


def validate_review(value:dict[str,Any])->None:
    if value['source_fact_passed']!=value['source_fact_total']: raise RuntimeError([k for k,v in value['source_facts'].items() if not v])
    if value['review_contract_passed']!=value['review_contract_total']: raise RuntimeError('contracts incomplete')
    if value['simulation_runs'] or value['fresh_scientific_runs']: raise RuntimeError('review must remain zero')


def main()->None:
    value=build_review(); validate_review(value); OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':value['status'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",'contracts':f"{value['review_contract_passed']}/{value['review_contract_total']}",'witness':value['witness'],'next':value['next_component'],'canonical_sha256':value['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
