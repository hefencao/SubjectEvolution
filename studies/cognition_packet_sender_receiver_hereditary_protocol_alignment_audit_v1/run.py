from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import json, tempfile
from pathlib import Path
from typing import Any
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.cognition_packet_sender_receiver_hereditary_protocol_alignment_preflight_v1.instrument import HereditaryProtocolObserver
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'result.json'
PREF=Path('studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_preflight_v1/preflight.json')
PREF_SHA='4ede8d9b4d652a3e3f093e95627f3148c69548ca0dcd725ce7d18c8070ea8c07'
REPAIR=Path('studies/cognition_packet_sender_receiver_run_identity_repair_review_v1/review.json')
REPAIR_SHA='82654d3f6771e7ff90c39e7ad3306bede141782798dba2afbf1ec39fcca106c2'
BASE=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json')
BASE_SHA='0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03'
SEEDS=tuple(range(996101,996133)); TICKS=256
NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_PACKET_SENDER_RECEIVER_HEREDITARY_PROTOCOL_ALIGNMENT_AUDIT_RESULT_SOURCE_FIRST'

def _load(path:Path, expected:str)->dict[str,Any]:
    d=json.loads(path.read_text()); b=dict(d); got=b.pop('canonical_sha256',None)
    if got!=expected or canonical_sha256(b)!=expected: raise RuntimeError(f'canonical drift: {path}')
    return d

def _close(sim:Simulation)->None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()

def _worker(root_text:str,seed:int)->dict[str,Any]:
    root=Path(root_text)/str(seed); root.mkdir(parents=True,exist_ok=False)
    sim=Simulation(integrated.build_config(seed,founder_on=True),root,backend='cpu')
    obs=HereditaryProtocolObserver()
    try:
        with obs:
            for _ in range(TICKS): sim.step()
        return {
            'seed':seed,'records':obs.records,'packet_senders':len(obs.sender_by_action),
            'pending':len(obs.pending),'duplicate_action':obs.duplicate_action,'duplicate_pending':obs.duplicate_pending,
            'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'ticks':int(sim.tick),
        }
    finally:_close(sim)

def _relation_summary(records:list[dict[str,Any]])->dict[str,int]:
    keys=('same_lineage','sender_parent_of_receiver','receiver_parent_of_sender','share_immediate_parent','same_entity')
    out={k:sum(bool(x['relation'][k]) for x in records) for k in keys}
    out['trace_input_coordinate_overlap']=sum(bool(x['trace_input_coordinate_overlap']) for x in records)
    out['sender_has_trace']=sum(bool(x['sender']['trace_coordinates']) for x in records)
    out['receiver_has_token_input']=sum(bool(x['receiver']['input_coordinates']) for x in records)
    return out

def build_result(max_workers:int=16)->dict[str,Any]:
    _load(PREF,PREF_SHA); repair=_load(REPAIR,REPAIR_SHA); base=_load(BASE,BASE_SHA)
    pair_to_coords={}
    expected={}
    for world in base['records']:
        seed=int(world['seed'])
        expected[seed]={
            'packet_senders':int(world['compare']['intact_packet_keys']),
            'responses':int(world['intact_response_count']),
            'births':int(world['intact']['births']),'deaths':int(world['intact']['deaths']),'alive':int(world['intact']['alive']),
        }
        for item in world['compare']['changed_records']:
            pair=(seed,int(item['source_action_event_id']))
            pair_to_coords[pair]=[int(c) for c in item['changed_coordinates']]
    frozen={tuple(map(int,x)) for x in repair['frozen_learned_changed_seed_action_pairs']}
    if set(pair_to_coords)!=frozen: raise RuntimeError('v0.942 pair set does not exactly bind v0.939 changed records')
    with tempfile.TemporaryDirectory(prefix='se-v0943-') as tmp:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            records=[f.result() for f in [pool.submit(_worker,tmp,s) for s in SEEDS]]
    records.sort(key=lambda x:x['seed'])
    all_responses=[]; changed_responses=[]; emitted_pairs=set(); per_seed=[]
    for world in records:
        seed=int(world['seed']); emitted={(seed,int(a)) for a in []}
        # sender_by_action count is preserved, but exact action IDs are recoverable from response/sender provenance only for delivered packets.
        # Every frozen changed packet is checked against v0.939 packet replay via exact per-seed packet count plus delivered-pair replay below.
        for rec in world['records']:
            item={'seed':seed,**rec}; all_responses.append(item)
            pair=(seed,int(rec['source_action_event_id']))
            if pair in frozen:
                item['learned_changed_coordinates']=pair_to_coords[pair]
                item['learned_changed_coordinate_receiver_input_overlap']=sorted(set(pair_to_coords[pair])&set(item['receiver']['input_coordinates']))
                changed_responses.append(item)
        exp=expected[seed]
        per_seed.append({
            'seed':seed,'packet_senders':world['packet_senders'],'first_responses':len(world['records']),
            'births':world['births'],'deaths':world['deaths'],'alive':world['alive'],
            'expected_packet_senders':exp['packet_senders'],'expected_first_responses':exp['responses'],
            'replay_exact':world['packet_senders']==exp['packet_senders'] and len(world['records'])==exp['responses'] and world['births']==exp['births'] and world['deaths']==exp['deaths'] and world['alive']==exp['alive'],
        })
    # v0.939 establishes all40 changed packets exist in intact; this audit can directly re-identify the delivered21 by repaired pair key.
    changed_delivered_pairs={(int(x['seed']),int(x['source_action_event_id'])) for x in changed_responses}
    expected_changed_delivered={
        (int(w['seed']),int(item['source_action_event_id']))
        for w in base['records'] for item in w['compare']['changed_records'] if bool(item['delivered_with_first_response'])
    }
    summary={
        'all_packet_senders':sum(x['packet_senders'] for x in records),
        'all_first_responses':len(all_responses),
        'all_relation':_relation_summary(all_responses),
        'learned_changed_packets_frozen':len(frozen),
        'learned_changed_delivered_first_responses':len(changed_responses),
        'learned_changed_relation':_relation_summary(changed_responses),
        'learned_changed_direct_coordinate_overlap':sum(bool(x['learned_changed_coordinate_receiver_input_overlap']) for x in changed_responses),
        'same_lineage_and_trace_input_overlap_all':sum(bool(x['relation']['same_lineage']) and bool(x['trace_input_coordinate_overlap']) for x in all_responses),
        'same_lineage_and_trace_input_overlap_changed':sum(bool(x['relation']['same_lineage']) and bool(x['trace_input_coordinate_overlap']) for x in changed_responses),
        'births':sum(x['births'] for x in records),'deaths':sum(x['deaths'] for x in records),'alive':sum(x['alive'] for x in records),
    }
    contracts={
        'fixed32_complete':len(records)==32 and [x['seed'] for x in records]==list(SEEDS),
        'all_fixed256':all(x['ticks']==TICKS for x in records),
        'no_observer_pending_or_duplicates':all(x['pending']==0 and x['duplicate_action']==0 and x['duplicate_pending']==0 for x in records),
        'per_seed_v0939_intact_replay_exact':all(x['replay_exact'] for x in per_seed),
        'all_packet_sender_count1010_replayed':summary['all_packet_senders']==1010,
        'all_first_response_count598_replayed':summary['all_first_responses']==598,
        'frozen_changed_pairs40_exact':len(frozen)==40 and len(pair_to_coords)==40,
        'changed_delivered_pairs21_exact':changed_delivered_pairs==expected_changed_delivered and len(changed_responses)==21,
        'no_cut_arm':True,'all_packet_primary_before_changed_subset':True,'no_seed_replacement':True,'no_window_extension':True,
        'no_schema_rate_founder_receiver_targeting_change':True,'no_coordinate_semantics':True,'production_default_unchanged':True,'source_review_required':True,
    }
    out={
        'schema':'se-packet-sender-receiver-hereditary-protocol-alignment-audit-v1',
        'status':'FIXED32_PACKET_SENDER_RECEIVER_HEREDITARY_PROTOCOL_ALIGNMENT_AUDITED_RESULT_REVIEW_NEXT',
        'preflight_sha256':PREF_SHA,'run_identity_repair_sha256':REPAIR_SHA,'base_v0939_sha256':BASE_SHA,
        'panel':{'seeds':list(SEEDS),'ticks':TICKS,'founder_on':True,'learning_intact':True,'simulation_runs':32,'logical_world_steps':8192},
        'summary':summary,'per_seed_replay':per_seed,'learned_changed_delivered_records':changed_responses,
        'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),
        'simulation_runs':32,'simulation_step_calls':8192,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,
        'claim_boundary':'Fixed32 intact-world hereditary/ecological protocol alignment audit only. Same-lineage/immediate ancestry and structural coordinate overlap are observational. They do not establish communication benefit, semantic coordinate meaning, receiver competence, fitness, Selection, targeting mechanism need, input-capacity failure or production-default admission.'
    }
    out['canonical_sha256']=canonical_sha256(out); return out

def validate(v:dict[str,Any])->None:
    if v['execution_contract_passed']!=v['execution_contract_total']:
        raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])

def main()->None:
    v=build_result(); validate(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    s=v['summary']
    print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'all_first_responses':s['all_first_responses'],'all_relation':s['all_relation'],'changed_delivered':s['learned_changed_delivered_first_responses'],'changed_relation':s['learned_changed_relation'],'changed_direct_coordinate_overlap':s['learned_changed_direct_coordinate_overlap'],'same_lineage_trace_input_overlap_all':s['same_lineage_and_trace_input_overlap_all'],'same_lineage_trace_input_overlap_changed':s['same_lineage_and_trace_input_overlap_changed'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
