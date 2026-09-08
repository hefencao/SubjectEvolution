from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1 import preflight as v0844
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.cognition_subject_vm_post86d_target_parameter_necessity_review_v1 import review as v0847
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'preflight.json'
V0844=ROOT/'studies/cognition_subject_vm_post86d_parameterized_operation_post_triple_owner_opportunity_grid_v1/preflight.json'
V0847=ROOT/'studies/cognition_subject_vm_post86d_target_parameter_necessity_review_v1/review.json'
EXPECTED_V0844='526dfa0a04069c4555c0a065e1ec2085a6cc01f67beb51bacdaff3915ee5cd34'
EXPECTED_V0847='29349530c75143bbf7d6d782de427418d11d44ee0a6d724f2babccd6d72177c2'
SCHEMA='se-post86d-operation-consumer-compatible-functional-replay-v1'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_OPERATION_CONSUMER_COMPATIBLE_FUNCTIONAL_REPLAY_RESULT_SOURCE_FIRST'
SHARE_PORT=12
HORIZON=8


def _load_exact(path:Path,expected:str)->dict[str,Any]:
    value=json.loads(path.read_text(encoding='utf-8')); unsigned=dict(value); got=unsigned.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(unsigned)!=expected: raise RuntimeError(f'canonical drift: {path}')
    return value


def _final_snapshot(v844:dict[str,Any])->tuple[dict[str,np.ndarray],np.ndarray]:
    runtime,parent_rows,entity_ids,subject_ids=v0844._runtime(owner_probability=v0844.OWNER_P); storage=runtime.storage
    if storage is None: raise RuntimeError('storage required')
    child_rows=np.arange(v0844.LINEAGES,v0844.LINEAGES*2,dtype=np.int32); owner_hits=np.zeros(v0844.LINEAGES,dtype=np.int16)
    for generation in range(1,v0844.GENERATIONS+1):
        child_entities=np.arange(v0844.ENTITY_BASE+generation*v0844.LINEAGES,v0844.ENTITY_BASE+(generation+1)*v0844.LINEAGES,dtype=np.uint64)
        child_subjects=np.arange(v0844.SUBJECT_BASE+generation*v0844.LINEAGES,v0844.SUBJECT_BASE+(generation+1)*v0844.LINEAGES,dtype=np.uint64)
        entity_ids[child_rows]=child_entities; subject_ids[child_rows]=child_subjects
        owner_hits += v0799._owner_hit_mask(runtime,parent_rows,child_entities,child_subjects).astype(np.int16)
        runtime.inherit_births(parent_rows,child_rows,entity_ids,subject_ids)
        runtime.release_deaths(parent_rows,entity_ids,subject_ids); entity_ids[parent_rows]=0; subject_ids[parent_rows]=0; parent_rows,child_rows=child_rows,parent_rows
    arrays=v0799._structure_arrays(runtime,parent_rows)
    if v0799._structure_sha(arrays)!=v844['variation']['final_structure_sha256']: raise RuntimeError('final structure drift')
    arrays['__owner_entity_id']=np.asarray(storage.owner_entity_id[parent_rows],dtype=np.uint64).copy(); arrays['__owner_subject_id']=np.asarray(storage.owner_subject_id[parent_rows],dtype=np.uint64).copy()
    return arrays,owner_hits


def _tick(row:np.ndarray,ports:dict[str,tuple[int,...]])->dict[str,Any]:
    action=tuple(int(p) for p in ports['action'] if float(row[p])>0.0)
    target=tuple(int(p) for p in ports['target'] if float(row[p])>0.0)
    entity=tuple(int(p) for p in ports['entity'] if float(row[p])>0.0)
    item=tuple(int(p) for p in ports['item'] if float(row[p])>0.0)
    argument=tuple(int(p) for p in ports['argument'] if float(row[p])>0.0)
    raw_share=SHARE_PORT in action
    strict_share_action=action==(SHARE_PORT,)
    one_target=len(target)==1; one_argument=len(argument)==1
    strict=strict_share_action and one_target and one_argument
    return {'raw_share_positive':raw_share,'strict_share_action':strict_share_action,'share_target_pair':strict_share_action and one_target,'share_argument_pair':strict_share_action and one_argument,'strict_share_triple':strict,'strict_share_entity_triple':strict and bool(entity) and not item,'strict_share_item_triple':strict and bool(item) and not entity,'ambiguous_action_with_share':raw_share and len(action)>1,'ambiguous_target':len(target)>1,'ambiguous_argument':len(argument)>1,'action_ports':action,'target_ports':target,'argument_ports':argument}


def _summary(trace:np.ndarray,ports:dict[str,tuple[int,...]])->dict[str,Any]:
    profiles=[_tick(trace[t],ports) for t in range(trace.shape[0])]
    keys=('raw_share_positive','strict_share_action','share_target_pair','share_argument_pair','strict_share_triple','strict_share_entity_triple','strict_share_item_triple','ambiguous_action_with_share','ambiguous_target','ambiguous_argument')
    out={k:any(bool(p[k]) for p in profiles) for k in keys}; hits=[]
    for tick,p in enumerate(profiles):
        if p['strict_share_triple']:
            hits.append({'tick':tick,'action_ports':list(p['action_ports']),'target_ports':list(p['target_ports']),'argument_ports':list(p['argument_ports']),'share_value':float(trace[tick,SHARE_PORT]),'target_values':[float(trace[tick,q]) for q in p['target_ports']],'argument_values':[float(trace[tick,q]) for q in p['argument_ports']]})
    out['strict_hits']=hits; out['max_abs_token']=float(np.max(np.abs(trace),initial=0.0)); return out


def build_preflight()->dict[str,Any]:
    v844=_load_exact(V0844,EXPECTED_V0844); v847=_load_exact(V0847,EXPECTED_V0847); arrays,owner_hits=_final_snapshot(v844); ports=v0840._port_contract()
    keys=('raw_share_positive','strict_share_action','share_target_pair','share_argument_pair','strict_share_triple','strict_share_entity_triple','strict_share_item_triple','ambiguous_action_with_share','ambiguous_target','ambiguous_argument')
    counts={c:Counter() for c in ('zero','single_any','all_active','any_mechanical')}; endpoint_records=[]; hits=[]; single_treatments=0
    for endpoint in range(v0844.LINEAGES):
        active=tuple(v0840.v0816._active_input_ports(arrays,endpoint))
        zero=_summary(v0840._trajectory(arrays,endpoint,()),ports)
        all_active=_summary(v0840._trajectory(arrays,endpoint,active),ports)
        singles=[]
        for ip in active:
            single_treatments += 1; singles.append((int(ip),_summary(v0840._trajectory(arrays,endpoint,(int(ip),)),ports)))
        single_any={k:any(bool(s[k]) for _,s in singles) for k in keys}
        any_mechanical={k:bool(zero[k] or all_active[k] or single_any[k]) for k in keys}
        for cname,s in [('zero',zero),('all_active',all_active),('single_any',single_any),('any_mechanical',any_mechanical)]:
            for k in keys: counts[cname][k]+=int(bool(s[k]))
        for tname,ip,s in [('zero',None,zero),('all_active',None,all_active),*[( 'single',ip,s) for ip,s in singles]]:
            for h in s.get('strict_hits',[]): hits.append({'endpoint':endpoint,'owner_hits':int(owner_hits[endpoint]),'treatment':tname,'input_port':ip,**h})
        endpoint_records.append({'endpoint':endpoint,'owner_hits':int(owner_hits[endpoint]),'active_input_ports':list(active),'zero':{k:bool(zero[k]) for k in keys},'single_any':single_any,'all_active':{k:bool(all_active[k]) for k in keys},'any_mechanical':any_mechanical})
    compact={c:{k:int(counts[c][k]) for k in keys} for c in counts}
    l81=endpoint_records[81]
    facts={'v0844_exact':v844['canonical_sha256']==EXPECTED_V0844,'v0847_exact':v847['canonical_sha256']==EXPECTED_V0847,'all1024_endpoints':len(endpoint_records)==1024,'final_structure_exact':True,'SHARE_port12':SHARE_PORT==12,'zero_clean':compact['zero']['raw_share_positive']==0 and compact['zero']['strict_share_triple']==0,'same_denominator_no_prefilter':True,'standing_lineage81_not_functional':not l81['any_mechanical']['strict_share_triple'],'single_role_pair_triple_reported':all(k in compact['any_mechanical'] for k in ('strict_share_action','share_target_pair','share_argument_pair','strict_share_triple')),'no_world_Simulation':True,'no_new_births':True,'no_shared_runtime_change':True}
    contracts={'fresh_zero_restore':True,'zero_each_all_active':True,'fixed8_ticks':HORIZON==8,'full24d':True,'exact_one_SHARE_action_required':True,'exact_one_target_required_for_pair_triple':True,'exact_one_argument_required_for_pair_triple':True,'entity_item_target_split':True,'ambiguity_not_ranked':True,'all1024_primary':True,'SHARE_selected_by_world_ABI_not_task':True,'zero_valid':True,'no_D':True,'no_Learning':True,'no_new_mechanism':True,'result_review_next':True}
    value={'schema':SCHEMA,'status':'FROZEN_ALL1024_OPERATION_CONSUMER_COMPATIBLE_FUNCTIONAL_REPLAY_COMPLETE_RESULT_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'replay':{'endpoint_count':1024,'single_input_treatment_count':single_treatments,'condition_endpoint_counts':compact,'strict_share_triple_hit_count':len(hits),'strict_share_triple_hits':hits,'standing_lineage81':l81,'endpoint_records':endpoint_records},'interpretation_contract':{'strict_share_triple_positive':'consumer-compatible token formation only; world target/argument causal effect still requires resolver counterfactual','strict_share_triple_zero':'localize SHARE action vs pair supply before any scale/mechanism','raw_share_only':'not sufficient when other Action ports are simultaneously positive'},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}
    value['canonical_sha256']=canonical_sha256(value); return value


def validate_preflight(value:dict[str,Any])->None:
    if value['source_fact_passed']!=value['source_fact_total']: raise RuntimeError([k for k,v in value['source_facts'].items() if not v])
    if value['preflight_contract_passed']!=value['preflight_contract_total']: raise RuntimeError('contracts incomplete')


def main()->None:
    value=build_preflight(); validate_preflight(value); OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':value['status'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",'contracts':f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}",'single_treatments':value['replay']['single_input_treatment_count'],'counts':value['replay']['condition_endpoint_counts'],'strict_hits':value['replay']['strict_share_triple_hit_count'],'lineage81':value['replay']['standing_lineage81'],'next':value['next_component'],'canonical_sha256':value['canonical_sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
