from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, time
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2]; STUDY=Path(__file__).resolve().parent
CORE=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
sys.path[:0]=[str(PROJECT),str(PROJECT/'src'),str(STUDY),str(CORE)]
from contract import (ENABLED_MOVEMENT_SCHEMA,ENABLED_NATAL_SCHEMA,EXECUTION_SCHEMA,EXPOSURE_WINDOW_STEPS,LOG_ROOT,MAXIMUM_TOTAL_WORLD_STEPS,NATAL_ENERGY_PER_DISTANCE,NATAL_MAX_DISTANCE,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,TRANSACTION_SCHEMA,canonical_sha256,verify_target)
from recorder import FunnelAccumulator,bearing_expression_cut_with_funnel
import runner_core as RC
from se.cfg import validate_config
from se.runtime.sim import Simulation
from se.subject_vm.storage import SubjectVMStorage

def close(sim:Simulation)->None: sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()
def build_config(seed:int,*,ticks:int):
    base=RC.build_config(seed,ticks=ticks,transaction_schema=TRANSACTION_SCHEMA)
    cfg=replace(base,entities=replace(base.entities,natal_dispersal_schema=ENABLED_NATAL_SCHEMA,natal_dispersal_max_distance=NATAL_MAX_DISTANCE,natal_dispersal_energy_per_distance=NATAL_ENERGY_PER_DISTANCE),policy=replace(base.policy,subject_entity_targeted_movement_mediation_schema=ENABLED_MOVEMENT_SCHEMA))
    validate_config(cfg)
    if cfg.entities.reproduction_transaction_schema!=TRANSACTION_SCHEMA or cfg.policy.subject_entity_targeted_movement_mediation_schema!=ENABLED_MOVEMENT_SCHEMA: raise ValueError('formal config drift')
    return cfg

def structural_signature_by_entity(sim:Simulation)->dict[int,str]:
    storage=sim.subject_vm.storage
    if storage is None: raise RuntimeError('structural observer requires SubjectVM storage')
    out={}
    for row in np.flatnonzero(sim.entities.alive).astype(np.int32).tolist():
        h=hashlib.sha256()
        for name in SubjectVMStorage.structural_array_names():
            value=np.asarray(getattr(storage,name)[row]); h.update(name.encode()); h.update(value.dtype.str.encode()); h.update(str(value.shape).encode()); h.update(value.tobytes())
        out[int(sim.entities.entity_id[row])]=h.hexdigest()
    return out

def run_seed(*,target:Path,result_root:Path,seed:int)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve(): raise ValueError('run-seed requires frozen result root')
    if seed not in SEEDS: raise ValueError('seed outside frozen panel')
    final=result_root/f'seed_{seed}'; partial=result_root/f'_partial_seed_{seed}'
    if final.exists() or partial.exists(): raise FileExistsError('seed output exists; no rerun')
    partial.mkdir(parents=True)
    cfg=build_config(seed,ticks=EXPOSURE_WINDOW_STEPS); sim=Simulation(cfg,partial/'common_source',backend='cpu'); RC.assert_builtin_resolver(sim)
    natural=RC.natural_module(); initial=np.flatnonzero(sim.entities.alive).astype(np.int32); graph_sha=natural.randomize_graph_structure(sim.subject_vm,initial,seed=seed)
    acc=FunnelAccumulator()
    try:
        with bearing_expression_cut_with_funnel(acc,structural_signature_provider=lambda:structural_signature_by_entity(sim)):
            for _ in range(EXPOSURE_WINDOW_STEPS): sim.step()
        if int(sim.tick)!=EXPOSURE_WINDOW_STEPS: raise RuntimeError('fixed diagnostic horizon drift')
    finally: close(sim)
    payload=acc.payload()
    if payload['calls']!=EXPOSURE_WINDOW_STEPS: raise RuntimeError('recorder call-count drift')
    record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,'funnel':payload,'world_steps':EXPOSURE_WINDOW_STEPS,'fixed_window_complete':True,'seed_replacement_used':False,'window_extension_used':False,'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
    record['record_sha256']=canonical_sha256(record)
    (partial/'seed_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n'); partial.rename(final); return record

def launch_panel(*,target:Path,result_root:Path,log_dir:Path,max_workers:int)->dict[str,Any]:
    info=verify_target(target)
    if result_root.resolve()!=RESULT_ROOT.resolve() or log_dir.resolve()!=LOG_ROOT.resolve(): raise ValueError('run-panel requires frozen result/log roots')
    if max_workers not in (0,16): raise ValueError('max-workers must be 0 or 16')
    if result_root.exists() or log_dir.exists(): raise FileExistsError('formal result/log root exists; no rerun')
    result_root.mkdir(parents=True); log_dir.mkdir(parents=True); workers=len(SEEDS) if max_workers==0 else min(16,len(SEEDS))
    pending=list(SEEDS); active={}; completed=[]; failure=None; script=Path(__file__).resolve()
    while pending or active:
        while pending and len(active)<workers and failure is None:
            seed=pending.pop(0); out=(log_dir/f'seed_{seed}.stdout.log').open('w'); err=(log_dir/f'seed_{seed}.stderr.log').open('w')
            proc=subprocess.Popen([sys.executable,str(script),'run-seed','--target',str(target),'--result-root',str(result_root),'--seed',str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True); active[seed]=(proc,out,err)
        for seed,(proc,out,err) in list(active.items()):
            rc=proc.poll()
            if rc is None: continue
            out.close(); err.close(); active.pop(seed)
            if rc!=0 and failure is None: failure=(seed,int(rc))
            elif rc==0: completed.append(seed)
        if failure:
            for proc,out,err in active.values():
                if proc.poll() is None:
                    try: os.killpg(proc.pid,15)
                    except ProcessLookupError: pass
            for proc,out,err in active.values():
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try: os.killpg(proc.pid,9)
                        except ProcessLookupError: pass
                    proc.wait()
                if not out.closed: out.close()
                if not err.closed: err.close()
            raise RuntimeError(f'seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun')
        if pending or active: time.sleep(0.2)
    finals=[result_root/f'seed_{seed}'/'seed_result.json' for seed in SEEDS]; partials=list(result_root.glob('_partial_seed_*'))
    if len(completed)!=len(SEEDS) or partials or not all(p.is_file() for p in finals): raise RuntimeError('panel completeness failed')
    steps=sum(int(json.loads(p.read_text())['world_steps']) for p in finals)
    if steps!=MAXIMUM_TOTAL_WORLD_STEPS: raise RuntimeError('diagnostic exact world-step budget drift')
    execution={'schema':EXECUTION_SCHEMA,'target_sha256':info['target_sha256'],'requested_max_workers':max_workers,'resolved_max_workers':workers,'completed_source_count':len(completed),'expected_source_count':len(SEEDS),'partial_source_count':0,'world_steps_observed':steps,'world_step_budget':MAXIMUM_TOTAL_WORLD_STEPS,'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False}
    (result_root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2)+'\n'); return execution

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); s=sub.add_parser('run-seed'); s.add_argument('--target',type=Path,required=True); s.add_argument('--result-root',type=Path,required=True); s.add_argument('--seed',type=int,required=True); p=sub.add_parser('run-panel'); p.add_argument('--target',type=Path,required=True); p.add_argument('--result-root',type=Path,default=RESULT_ROOT); p.add_argument('--log-dir',type=Path,default=LOG_ROOT); p.add_argument('--max-workers',type=int,required=True,choices=(0,16)); a=ap.parse_args()
    if a.cmd=='run-seed':
        r=run_seed(target=a.target.resolve(),result_root=a.result_root.resolve(),seed=a.seed); print(json.dumps({'seed':a.seed,'record_sha256':r['record_sha256']}))
    else: print(json.dumps(launch_panel(target=a.target.resolve(),result_root=a.result_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=a.max_workers)))
if __name__=='__main__': main()
