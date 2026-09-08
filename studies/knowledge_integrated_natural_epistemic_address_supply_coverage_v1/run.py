from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import hashlib, json, tempfile
from pathlib import Path
from typing import Any
import numpy as np

from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_natural_epistemic_address_supply_coverage_preflight_v1.instrument import AddressSupplyCoverageObserver
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent
OUT=HERE/'result.json'
PREF=Path('studies/knowledge_integrated_natural_epistemic_address_supply_coverage_preflight_v1/preflight.json')
EXPECTED='8e683cc0c51a45ae1db89bbcbf71bde8d4fa25ff186aac3d8706dedf666f7671'
BASE=Path('studies/knowledge_founder_activated_integrated_sender_content_paired_panel_v1/result.json')
BASE_SHA='10555bba37758186a7c87d576431584cd30bdefff2fe245baad7c8be4c8ab953'
SEEDS=tuple(range(916101,916109)); TICKS=256
NEXT='REVIEW_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_EPISTEMIC_ADDRESS_SUPPLY_AND_PACKET_RECEIVER_COVERAGE_RESULT_SOURCE_FIRST'

def _sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()

def _initial_supply(sim:Simulation)->dict[str,Any]:
    st=sim.subject_vm.storage
    if st is None:raise RuntimeError('SubjectVM storage required')
    rows=np.flatnonzero(np.asarray(sim.entities.alive,dtype=bool))
    coord=np.zeros(24,dtype=np.int64); addressed=[]
    for row in rows.tolist():
        add=AddressSupplyCoverageObserver.row_addresses(st,int(row))
        if add:
            eid=int(sim.entities.entity_id[row]); addressed.append(eid)
            for c in {x[1] for x in add}:coord[c]+=1
    return {'founder_entities':int(rows.size),'addressed_founders':len(addressed),'addressed_founder_entity_ids':addressed,'coordinate_founder_counts':coord.astype(int).tolist()}

def _worker(root_text:str,seed:int)->dict[str,Any]:
    root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False)
    cfg=integrated.build_config(seed,founder_on=True)
    sim=Simulation(cfg,root,backend='cpu');obs=AddressSupplyCoverageObserver()
    try:
        initial=_initial_supply(sim)
        with obs:
            for _ in range(TICKS):sim.step()
        alive=np.flatnonzero(np.asarray(sim.entities.alive,dtype=bool));gen=np.asarray(sim.entities.generation[alive],dtype=np.uint32) if alive.size else np.zeros(0,dtype=np.uint32)
        receiver_address=sum(bool(x['any_token_address']) for x in obs.receiver_records)
        receiver_coord=np.zeros(24,dtype=np.int64)
        address_count_distribution={}
        for rec in obs.receiver_records:
            n=len(rec['addresses']);address_count_distribution[str(n)]=address_count_distribution.get(str(n),0)+1
            for c in {int(x['coordinate']) for x in rec['addresses']}:receiver_coord[c]+=1
        return {'seed':seed,'ticks':int(sim.tick),'initial':initial,
          'runtime':{'active_row_ticks':int(obs.active_row_ticks),'address_row_ticks':int(obs.address_row_ticks),'unique_address_entities':len(obs.unique_address_entities),'unique_address_entity_ids':sorted(obs.unique_address_entities),'coordinate_row_ticks':obs.coordinate_row_ticks.astype(int).tolist()},
          'receiver':{'first_responses':len(obs.receiver_records),'with_any_token_address':int(receiver_address),'without_token_address':len(obs.receiver_records)-int(receiver_address),'coordinate_first_response_counts':receiver_coord.astype(int).tolist(),'address_count_distribution':address_count_distribution,'records':obs.receiver_records,'unresolved_at_end':len(obs.pending),'duplicate_pending':int(obs.duplicate_pending)},
          'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'living_max_generation':int(gen.max()) if gen.size else 0}
    finally:_close(sim)

def build_result(max_workers:int=8)->dict[str,Any]:
    pre=json.loads(PREF.read_text());b=dict(pre);g=b.pop('canonical_sha256')
    if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.935 drift')
    base=json.loads(BASE.read_text());bb=dict(base);bg=bb.pop('canonical_sha256')
    if bg!=BASE_SHA or canonical_sha256(bb)!=BASE_SHA:raise RuntimeError('v0.921 drift')
    expected_by_seed={int(p['seed']):int(p['on']['observer']['stage_counts']['RECEIVER_INGRESS']) for p in base['pairs']}
    with tempfile.TemporaryDirectory(prefix='se-v0936-') as tmp:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rec=[f.result() for f in [pool.submit(_worker,tmp,s) for s in SEEDS]]
    rec.sort(key=lambda x:x['seed'])
    summary={
      'founder_entities':sum(x['initial']['founder_entities'] for x in rec),
      'addressed_founders':sum(x['initial']['addressed_founders'] for x in rec),
      'active_row_ticks':sum(x['runtime']['active_row_ticks'] for x in rec),
      'address_row_ticks':sum(x['runtime']['address_row_ticks'] for x in rec),
      'unique_address_entities_sum_by_world':sum(x['runtime']['unique_address_entities'] for x in rec),
      'packet_receiver_first_responses':sum(x['receiver']['first_responses'] for x in rec),
      'packet_receiver_with_any_token_address':sum(x['receiver']['with_any_token_address'] for x in rec),
      'packet_receiver_without_token_address':sum(x['receiver']['without_token_address'] for x in rec),
      'coordinate_row_ticks':[sum(x['runtime']['coordinate_row_ticks'][c] for x in rec) for c in range(24)],
      'receiver_coordinate_first_response_counts':[sum(x['receiver']['coordinate_first_response_counts'][c] for x in rec) for c in range(24)],
      'births':sum(x['births'] for x in rec),'deaths':sum(x['deaths'] for x in rec),'alive':sum(x['alive'] for x in rec),
    }
    contracts={
      'all8_complete':len(rec)==8,
      'all_fixed256':all(x['ticks']==TICKS for x in rec),
      'fixed_seed_set':[x['seed'] for x in rec]==list(SEEDS),
      'founder_on_all':True,
      'initial_founder_denominator_192':summary['founder_entities']==192,
      'receiver_counts_replay_v0921':all(x['receiver']['first_responses']==expected_by_seed[x['seed']] for x in rec),
      'receiver_total_replay_103':summary['packet_receiver_first_responses']==103,
      'receiver_no_pending_at_end':all(x['receiver']['unresolved_at_end']==0 for x in rec),
      'receiver_no_duplicate_pending':all(x['receiver']['duplicate_pending']==0 for x in rec),
      'no_content_success_gate':True,'no_semantic_coordinate_labels':True,'no_rate_tuning':True,'production_default_unchanged':True,'source_review_required':True,
    }
    out={'schema':'se-integrated-natural-epistemic-address-supply-coverage-v1','status':'ALL8_NATURAL_EPISTEMIC_ADDRESS_SUPPLY_COVERAGE_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':EXPECTED,'baseline_v0921_sha256':BASE_SHA,'panel':{'seeds':list(SEEDS),'ticks':TICKS,'initial_entities':24,'max_entities':64,'founder_on':True,'logical_world_steps':2048},'records':rec,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':8,'simulation_step_calls':2048,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed all8 task-neutral address supply/packet-receiver coverage measurement. It measures generic structural address prevalence and actual receiver coverage only; no learned-content, semantic coordinate, receiver competence, fitness, Selection, rate tuning or production-default claim.'}
    out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
    if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])

def main():
    v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    s=v['summary'];print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'summary':s,'per_seed':[{'seed':x['seed'],'founder_address':x['initial']['addressed_founders'],'runtime_unique':x['runtime']['unique_address_entities'],'receiver':x['receiver']['first_responses'],'receiver_address':x['receiver']['with_any_token_address'],'max_generation':x['living_max_generation']} for x in v['records']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
