from __future__ import annotations
import json, tempfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any
from se.cfg import validate_config
from studies.knowledge_natural_horizontal_u0_composition_review_v1.review import build_candidate
from .contract import canonical_sha256

def build_development_config(*,seed:int,ticks:int=1000,initial_entities:int=24,max_entities:int=64):
    base,candidate=build_candidate()
    cfg=replace(candidate,run=replace(candidate.run,seed=int(seed),ticks=int(ticks)),world=replace(candidate.world,initial_entities=int(initial_entities),max_entities=int(max_entities)))
    validate_config(cfg)
    return base,candidate,cfg

def config_contract(cfg)->dict[str,Any]:
    t=cfg.subject_vm.topology_evolution
    return {"seed":int(cfg.run.seed),"ticks":int(cfg.run.ticks),"initial_entities":int(cfg.world.initial_entities),"max_entities":int(cfg.world.max_entities),"NGLK_enabled":bool(cfg.subject_vm.node_local_mutation_linkage.enabled),"genome_organization_enabled":bool(cfg.subject_vm.genome_organization.enabled),"readback_enabled":bool(cfg.subject_vm.epistemic_readback.enabled),"input_schema":str(t.node_input_address_mutation_schema),"input_presence_probability":float(t.node_input_presence_probability),"topology_owner_probability":float(t.mutation_probability),"packet_enabled":bool(cfg.knowledge.epistemic_packet.enabled)}

def _validate_worker(position:int,root_text:str)->dict[str,Any]:
    root=Path(root_text); partial=root/f"_partial_{position}"; final=root/f"worker_{position}"
    partial.mkdir(parents=True,exist_ok=False)
    _,_,cfg=build_development_config(seed=7861000+int(position))
    c=config_contract(cfg)
    rec={"position":int(position),"config":c,"simulation_constructed":False,"simulation_step_calls":0,"scientific_outcome_read":False}
    rec["record_sha256"]=canonical_sha256(rec)
    (partial/'validation.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
    partial.rename(final)
    return rec

def validate_process_shell()->dict[str,Any]:
    with tempfile.TemporaryDirectory(prefix='se-v0786-') as tmp:
        root=Path(tmp)
        with ProcessPoolExecutor(max_workers=2) as pool:
            recs=list(pool.map(_validate_worker,(0,1),(str(root),str(root))))
        finals=sorted(p.name for p in root.glob('worker_*'))
        partials=sorted(p.name for p in root.glob('_partial_*'))
    return {"worker_count":len(recs),"positions":[r['position'] for r in recs],"all_simulation_constructed_false":all(not r['simulation_constructed'] for r in recs),"all_step_calls_zero":all(r['simulation_step_calls']==0 for r in recs),"all_scientific_outcome_unread":all(not r['scientific_outcome_read'] for r in recs),"atomic_final_dirs":finals,"partial_dirs_after_closeout":partials,"worker_record_sha256":[r['record_sha256'] for r in recs]}
