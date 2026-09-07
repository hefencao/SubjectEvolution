from __future__ import annotations
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, replace
import hashlib, json, os, shutil
from pathlib import Path
from typing import Any, Iterable
import numpy as np
from se.cfg import load_config, validate_config
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation
from se.subject_vm.config import subject_vm_input_port_width
from studies.cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1.preflight import subject_vm_config
from studies.cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1.observer import FormationDriveRetentionObserver

FUNNEL_FIELDS=(
 'birth_count','formation_birth_count','candidate_activated_birth_count','input_edge_driven_birth_count',
 'nonzero_trace_birth_count','reproduce_attempt_birth_count','accepted_parent_birth_count',
 'transmission_events_from_formed_parents','transmission_events_preserving_affordance',
)

def canonical(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_config(*,seed:int,ticks:int):
 base=load_config('configs/mvp_small.json')
 cfg=replace(base,run=replace(base.run,seed=int(seed),ticks=int(ticks)),world=replace(base.world,initial_entities=24,max_entities=64),subject_vm=subject_vm_config(mutation_probability=0.01))
 validate_config(cfg)
 if cfg.knowledge.enabled: raise RuntimeError('cohistory panel requires Knowledge OFF')
 if subject_vm_input_port_width(cfg.subject_vm.activation)!=86: raise RuntimeError('cohistory panel requires ordinary86D')
 if cfg.subject_vm.node_local_mutation_linkage.enabled or cfg.subject_vm.genome_organization.enabled: raise RuntimeError('cohistory panel requires NGLK/GenomeOrganization OFF')
 return cfg

def config_contract(cfg)->dict[str,Any]:
 t=cfg.subject_vm.topology_evolution
 return {'seed':int(cfg.run.seed),'ticks':int(cfg.run.ticks),'initial_entities':int(cfg.world.initial_entities),'max_entities':int(cfg.world.max_entities),'input_width':int(subject_vm_input_port_width(cfg.subject_vm.activation)),'knowledge_enabled':bool(cfg.knowledge.enabled),'NGLK_enabled':bool(cfg.subject_vm.node_local_mutation_linkage.enabled),'genome_organization_enabled':bool(cfg.subject_vm.genome_organization.enabled),'topology_owner_probability':float(t.mutation_probability),'input_schema':str(t.node_input_address_mutation_schema)}

def close_sim(sim:Simulation)->None:
 sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()

def run_seed(result_root:str,seed:int,ticks:int)->dict[str,Any]:
 root=Path(result_root); partial=root/f'_partial_seed_{int(seed)}'; final=root/f'seed_{int(seed)}'
 if partial.exists() or final.exists(): raise RuntimeError(f'cohistory worker root already exists for seed {seed}')
 partial.mkdir(parents=True)
 cfg=build_config(seed=int(seed),ticks=int(ticks)); sim=Simulation(cfg,partial/'run',backend='cpu'); observer=FormationDriveRetentionObserver(sim)
 try:
  with observer:
   for _ in range(int(ticks)):
    sim.step(); observer.register_post_step()
  checkpoint=sim.save_full_checkpoint(partial/'final.sechk'); meta,_=read_checkpoint_bundle(checkpoint)
  payload=observer.payload(); topology=asdict(sim.subject_vm.topology_evolution_accounting)
  record={'schema':'se-post86d-natural-cohistory-world-raw-v1','seed':int(seed),'ticks':int(sim.tick),'total_births':int(sim.total_births),'total_deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'checkpoint_state_sha256':meta['state_sha256'],'checkpoint_config_sha256':meta['config_sha256'],'config_contract':config_contract(cfg),'topology_evolution_accounting':topology,'observer':payload,'scientific_assessment_performed':False,'fresh':False}
  record['canonical_sha256']=canonical(record)
 finally:
  close_sim(sim)
 # All writers are closed before raw serialization/atomic publication.
 (partial/'result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 partial.rename(final)
 return {'seed':int(seed),'final_dir':final.name,'canonical_sha256':record['canonical_sha256'],'state_sha256':record['checkpoint_state_sha256'],'births':record['total_births']}

def run_panel(result_root:Path,seeds:Iterable[int],*,ticks:int,max_workers:int)->dict[str,Any]:
 root=Path(result_root); seed_list=[int(v) for v in seeds]
 if root.exists(): raise RuntimeError('cohistory result root already exists')
 root.mkdir(parents=True)
 futures={}
 with ProcessPoolExecutor(max_workers=int(max_workers)) as pool:
  for seed in seed_list: futures[pool.submit(run_seed,str(root),seed,int(ticks))]=seed
  rows=[]
  for future in as_completed(futures): rows.append(future.result())
 rows.sort(key=lambda x:x['seed'])
 partial=sorted(p.name for p in root.glob('_partial_seed_*')); finals=sorted(p.name for p in root.glob('seed_*'))
 manifest={'schema':'se-post86d-natural-cohistory-panel-raw-manifest-v1','seeds':seed_list,'ticks_per_world':int(ticks),'max_workers':int(max_workers),'worker_count':len(rows),'final_count':len(finals),'partial_count':len(partial),'partials':partial,'workers':rows,'scientific_assessment_performed':False,'fresh':False}
 manifest['canonical_sha256']=canonical(manifest); (root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); return manifest
