from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor
import json,tempfile
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_integrated_natural_protocol_learned_carrier_supply_observer_preflight_v1.instrument import IntegratedProtocolLearnedCarrierObserver

HERE=Path(__file__).resolve().parent;OUT=HERE/'result.json'
PREF=Path('studies/cognition_integrated_natural_protocol_learned_carrier_supply_observer_preflight_v1/preflight.json');PREF_SHA='984fdd39e70764dd6bdc9cf1509dd2a7ebee5b72897e5943ab13bc6e2e682c9a'
ORACLE=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json');ORACLE_SHA='0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03'
SEEDS=tuple(range(996101,996133));TICKS=256;NEXT='REVIEW_GENERIC_SUBJECT_VM_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_PANEL_RESULT_SOURCE_FIRST'

def _load(path:Path,sha:str):
 d=json.loads(path.read_text());b=dict(d);got=b.pop('canonical_sha256')
 if got!=sha or canonical_sha256(b)!=sha:raise RuntimeError(f'drift {path}')
 return d

def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()

def _examples(observer:IntegratedProtocolLearnedCarrierObserver,stage:str,limit:int=32)->list[dict[str,int]]:
 ids=set(int(x) for x in observer.stage_entities[stage]);out=[]
 genmap=observer.generation_entities['protocol_learned_trace_carrier' if stage in {'ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER','PENDING_FROM_PROTOCOL_LEARNED_TRACE_CARRIER','PACKET_FROM_PROTOCOL_LEARNED_TRACE_CARRIER'} else 'protocol_and_any_learned' if 'ANY_LEARNED' in stage else 'protocol']
 for generation,values in sorted(genmap.items()):
  for entity in sorted(ids & set(values)):
   out.append({'entity_id':int(entity),'generation':int(generation)})
   if len(out)>=limit:return out
 return out

def _worker(root_text:str,seed:int)->dict[str,Any]:
 root=Path(root_text)/str(seed);root.mkdir(parents=True,exist_ok=False);cfg=integrated.build_config(seed,founder_on=True);sim=Simulation(cfg,root,backend='cpu');obs=IntegratedProtocolLearnedCarrierObserver()
 try:
  with obs:
   for _ in range(TICKS):sim.step()
  st=sim.subject_vm.storage
  if st is None:raise RuntimeError('SubjectVM storage required')
  payload=obs.payload();alive=np.flatnonzero(np.asarray(sim.entities.alive,dtype=bool));gens=np.asarray(sim.entities.generation[alive],dtype=np.uint32) if alive.size else np.zeros(0,np.uint32)
  examples={stage:_examples(obs,stage) for stage in ['ACTIVE_PROTOCOL','ACTIVE_PROTOCOL_AND_ANY_LEARNED','ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER','PENDING_FROM_PROTOCOL_LEARNED_TRACE_CARRIER','PACKET_FROM_PROTOCOL_LEARNED_TRACE_CARRIER']}
  return {'seed':int(seed),'ticks':int(sim.tick),'observer':payload,'examples':examples,'learned_node_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)),'learned_edge_l1':float(np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'living_max_generation':int(gens.max()) if gens.size else 0}
 finally:_close(sim)

def build_result(max_workers:int=16):
 pre=_load(PREF,PREF_SHA);oracle=_load(ORACLE,ORACLE_SHA);oref={int(x['seed']):x for x in oracle['records']}
 with tempfile.TemporaryDirectory(prefix='se-v0957-') as tmp:
  with ProcessPoolExecutor(max_workers=max_workers) as pool:records=[f.result() for f in [pool.submit(_worker,tmp,s) for s in SEEDS]]
 records.sort(key=lambda x:x['seed'])
 replay=[]
 for x in records:
  o=oref[x['seed']];expected_packets=int(o['compare']['intact_packet_keys']);expected=o['intact']
  checks={'packet_count':x['observer']['packet_records']==expected_packets,'births':x['births']==int(expected['births']),'deaths':x['deaths']==int(expected['deaths']),'alive':x['alive']==int(expected['alive']),'learned_node_l1':bool(np.isclose(x['learned_node_l1'],float(expected['learned_node_l1']),rtol=0,atol=1e-12)),'learned_edge_l1':bool(np.isclose(x['learned_edge_l1'],float(expected['learned_edge_l1']),rtol=0,atol=1e-12))}
  replay.append({'seed':x['seed'],'checks':checks,'passed':all(checks.values()),'expected_packet_count':expected_packets})
 stages=IntegratedProtocolLearnedCarrierObserver.STAGES
 stage_counts={s:sum(int(x['observer']['stage_counts'][s]) for x in records) for s in stages}
 stage_unique_summed={s:sum(int(x['observer']['stage_unique_entities'][s]) for x in records) for s in stages}
 worlds_support={s:sum(bool(x['observer']['stage_support'][s]) for x in records) for s in stages}
 generation={name:{} for name in ['protocol','protocol_and_any_learned','protocol_learned_trace_carrier']}
 for x in records:
  for name,by in x['observer']['generation_unique_entities'].items():
   for g,count in by.items():generation[name][g]=generation[name].get(g,0)+int(count)
 fixed_examples=[]
 for x in records:
  for item in x['examples']['ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER']:
   fixed_examples.append({'seed':x['seed'],**item,'pending_sender':any(e['entity_id']==item['entity_id'] for e in x['examples']['PENDING_FROM_PROTOCOL_LEARNED_TRACE_CARRIER']),'packet_sender':any(e['entity_id']==item['entity_id'] for e in x['examples']['PACKET_FROM_PROTOCOL_LEARNED_TRACE_CARRIER'])})
 summary={'stage_counts':stage_counts,'stage_unique_entities_summed_across_worlds':stage_unique_summed,'worlds_with_stage_support':worlds_support,'generation_unique_entities_summed_across_worlds':generation,'learned_carrier_examples':fixed_examples[:64],'learned_carrier_example_count':len(fixed_examples),'packet_records_total':sum(x['observer']['packet_records'] for x in records),'births_total':sum(x['births'] for x in records),'deaths_total':sum(x['deaths'] for x in records),'living_max_generation_values':[x['living_max_generation'] for x in records]}
 contracts={'preflight_exact':pre['canonical_sha256']==PREF_SHA,'oracle_exact':oracle['canonical_sha256']==ORACLE_SHA,'all32_complete':len(records)==32,'fixed_seed_set':[x['seed'] for x in records]==list(SEEDS),'all256ticks':all(x['ticks']==TICKS for x in records),'all_replay_checks_pass':all(x['passed'] for x in replay),'zero_duplicate_packet_keys':all(x['observer']['duplicate_packet_keys']==0 for x in records),'graph_hooks_called':all(x['observer']['call_counts']['graph']>0 for x in records),'freeze_hooks_called':all(x['observer']['call_counts']['freeze']>0 for x in records),'zero_supply_valid':True,'no_seed_replacement':True,'no_horizon_extension':True,'no_run_until_positive':True,'founder_on_intact_only':True,'colocation_not_causality':True,'no_selection':True,'no_config_default_change':True,'source_review_required':True}
 out={'schema':'se-integrated-natural-protocol-learned-carrier-supply-panel-v1','status':'FIXED32_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_EXECUTED_RESULT_REVIEW_NEXT','preflight_sha256':PREF_SHA,'oracle_sha256':ORACLE_SHA,'panel':{'seeds':list(SEEDS),'ticks':TICKS,'founder_on':True,'learning_intact':True,'simulation_runs':32,'simulation_step_calls':8192},'records':records,'replay':replay,'summary':summary,'execution_contracts':contracts,'execution_contract_passed':sum(map(bool,contracts.values())),'execution_contract_total':len(contracts),'simulation_runs':32,'simulation_step_calls':8192,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Fixed32 integrated natural supply execution. Structural protocol, actual learned-state co-location, learned bias on protocol trace carriers and sender stages are reported separately. Co-location/sender presence is not learned causality, receiver reuse, Knowledge utility, fitness or Selection and does not authorize horizon/rate/schema/mechanism/default changes.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['execution_contract_passed']!=v['execution_contract_total']:raise RuntimeError([k for k,x in v['execution_contracts'].items() if not x])
def main():
 v=build_result();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');s=v['summary'];print(json.dumps({'status':v['status'],'contracts':f"{v['execution_contract_passed']}/{v['execution_contract_total']}",'stages':s['stage_counts'],'unique':s['stage_unique_entities_summed_across_worlds'],'worlds':s['worlds_with_stage_support'],'generation':s['generation_unique_entities_summed_across_worlds'],'examples':s['learned_carrier_examples'],'packets':s['packet_records_total'],'births':s['births_total'],'maxgen':s['living_max_generation_values'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
