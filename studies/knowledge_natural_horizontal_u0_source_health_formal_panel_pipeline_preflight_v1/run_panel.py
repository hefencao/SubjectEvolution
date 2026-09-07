from __future__ import annotations
import json,os,time
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from se.runtime.sim import Simulation
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.run_panel import build_development_config,config_contract
from .contract import EXEC_SCHEMA,SEED_SCHEMA,canonical_sha256,verify_target
from .observer import FormalWorldObserver
def close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def run_seed(*,target_path:str,result_root:str,seed:int):
 target=verify_target(Path(target_path));root=Path(result_root)
 if root.name!=target['result_root_name']:raise ValueError('result root name drift')
 if int(seed) not in target['seeds']:raise ValueError('seed outside target')
 final=root/f'seed_{seed}';partial=root/f'_partial_seed_{seed}'
 if final.exists() or partial.exists():raise FileExistsError('seed output exists; no rerun')
 partial.mkdir(parents=True)
 _,_,cfg=build_development_config(seed=int(seed),ticks=int(target['ticks_per_source']),initial_entities=int(target['initial_entities']),max_entities=int(target['max_entities']))
 cc=config_contract(cfg)
 if cc['NGLK_enabled'] or cc['input_schema']!='legacy-flat-v1' or cc['input_presence_probability']!=0.0 or cc['readback_enabled'] or cc['genome_organization_enabled']:raise RuntimeError('U0 config drift')
 sim=Simulation(cfg,partial/'run',backend='cpu');observer=FormalWorldObserver();record=None
 try:
  with observer:
   for _ in range(int(target['ticks_per_source'])):sim.step()
  raw=observer.payload()
  record={'schema':SEED_SCHEMA,'target_sha256':target['canonical_sha256'],'seed':int(seed),'world_steps':int(sim.tick),'total_births':int(sim.total_births),'total_deaths':int(sim.total_deaths),'final_alive':int(sim.entities.alive.sum()),'stage_counts':raw['stage_counts'],'stage_support':raw['stage_support'],'content_sidecars':raw['content_sidecars'],'content_support':raw['content_support'],'call_counts':raw['call_counts'],'join_misses':raw['join_misses'],'source_action_record_count':raw['source_action_record_count'],'physical_event_record_count':raw['physical_event_record_count'],'ingress_event_record_count':raw['ingress_event_record_count'],'scientific_assessment_performed':False,'seed_replacement_used':False,'window_extension_used':False,'run_until_positive':False,'selection_qualification':False,'V7_authorized':False}
 finally:
  close(sim)
 assert record is not None
 record['record_sha256']=canonical_sha256(record);(partial/'seed_raw.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n');partial.rename(final);return record
def run_panel(*,target_path:str,result_root:str,max_workers:int=16):
 target=verify_target(Path(target_path));root=Path(result_root)
 if root.name!=target['result_root_name']:raise ValueError('result root name drift')
 if root.exists():raise FileExistsError('result root exists; no rerun')
 if int(max_workers) not in (0,16):raise ValueError('max_workers must be0 or16')
 root.mkdir(parents=True);workers=len(target['seeds']) if int(max_workers)==0 else min(16,len(target['seeds']));records=[]
 with ProcessPoolExecutor(max_workers=workers) as pool:
  fut={pool.submit(run_seed,target_path=str(target_path),result_root=str(root),seed=int(seed)):int(seed) for seed in target['seeds']}
  for f in as_completed(fut):records.append(f.result())
 records=sorted(records,key=lambda x:x['seed']);partials=list(root.glob('_partial_seed_*'))
 if len(records)!=len(target['seeds']) or partials:raise RuntimeError('panel completeness drift')
 execution={'schema':EXEC_SCHEMA,'target_sha256':target['canonical_sha256'],'requested_max_workers':int(max_workers),'resolved_max_workers':workers,'completed_source_count':len(records),'expected_source_count':len(target['seeds']),'partial_source_count':0,'world_steps_observed':sum(r['world_steps'] for r in records),'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False}
 execution['canonical_sha256']=canonical_sha256(execution);(root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2)+'\n');return execution
