"""SG-22 debit-conserved newborn provisioning / learning cold-start diagnostic."""
from __future__ import annotations
from dataclasses import replace
from pathlib import Path
from typing import Any
import argparse,json,multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np

from ..cfg import validate_config
from ..runtime.sim import Simulation
from ..runtime.reproduction import FIXED_CONSERVATIVE_REPRODUCTION_SCHEMA, reproduction_energy_cost, reproduction_energy_requirement, offspring_energy_endowment
from .subject_vm_denovo_context_joint_value_formation_sg19 import Parameters,_configured,_configure_graph
from .subject_vm_context_conditioned_joint_opportunity_sg18 import REP_READOUT_NODE,_apply_opportunities
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows,_row_by_entity_id

SCHEMA='se-subject-vm-newborn-provisioning-cold-start-sg22-study-v1'
ARM_SCHEMA='se-subject-vm-newborn-provisioning-cold-start-sg22-arm-v1'
VARIANTS=('legacy','conservative-0.63','conservative-0.90')
ARMS=tuple(f'{v}-{kind}' for v in VARIANTS for kind in ('mixed','sham'))
DEVELOPMENT_SEEDS=(32001,32002)
FORMAL_SEEDS=(1718459204,594068237,1469975311,821346955,195046328,1085362744,1532609817,672419830)
TARGET_SCHEMA='se-subject-vm-newborn-provisioning-cold-start-sg22-target-v1'
ASSESSMENT_SCHEMA='se-subject-vm-newborn-provisioning-cold-start-sg22-assessment-v1'


def _variant_config(seed:int,p:Parameters,variant:str):
    cfg=_configured(seed,p,evolve_readout=False); e=cfg.entities
    if variant=='legacy': return cfg
    if variant=='conservative-0.63': investment,overhead=0.63,0.77
    elif variant=='conservative-0.90': investment,overhead=0.90,0.50
    else: raise ValueError(variant)
    entities=replace(e,reproduction_schema=FIXED_CONSERVATIVE_REPRODUCTION_SCHEMA,reproduction_cost=overhead,reproduction_parent_reserve=1.4,reproduction_investment_levels=(investment,),reproduction_threshold=2.8)
    cfg=replace(cfg,entities=entities); validate_config(cfg); return cfg


def _physics(cfg)->dict[str,float|str]:
    g=np.zeros((1,8),dtype=np.float32)
    return {'schema':cfg.entities.reproduction_schema,'parent_debit':float(reproduction_energy_cost(g,cfg)[0]),'eligibility_requirement':float(reproduction_energy_requirement(g,cfg)[0]),'newborn_endowment':float(offspring_energy_endowment(g,cfg)[0])}


def _run_arm(*,seed:int,arm:str)->dict[str,Any]:
    if arm not in ARMS: raise ValueError(arm)
    variant=next(v for v in VARIANTS if arm.startswith(v+'-')); mixed=arm.endswith('-mixed')
    p=Parameters(seeds=(seed,)); p.validate(); cfg=_variant_config(seed,p,variant)
    sim=Simulation(cfg,Path('/tmp')/f'sg22-{seed}-{arm}',backend='cpu'); sim.freeze_genotype=True
    initial=_alive_rows(sim); sim.entities.genotype[initial]=np.float32(0); sim.entities.energy[initial]=np.float32(p.initial_energy); sim.entities.integrity[initial]=np.float32(1); sim.entities.fertility[initial]=np.float32(0); sim.entities.x[initial]=np.float32(.5); sim.entities.y[initial]=np.float32(.5)
    _configure_graph(sim,initial,p,controlled_value=True); st=sim.subject_vm.storage; assert st is not None
    rows=initial.tolist(); half=len(rows)//2; perm=np.random.default_rng(int(seed)^0x53473231).permutation(len(rows)).tolist(); gf={int(idx):('A' if rank<half else 'B') for rank,idx in enumerate(perm)}; group={}
    for i,row in enumerate(rows):
        g=gf[i]; group[int(sim.entities.entity_id[row])]=g
        if g=='A' or not mixed: st.node_modulation_gate[row,REP_READOUT_NODE]=np.float32(0)
    births={'A':0,'B':0}; exact=True
    for tick in range(p.horizon_ticks):
        sim.tick=tick; _,_,ok=_apply_opportunities(sim,p,tick); exact &= bool(ok); before=dict(group); sim.step(); row_by=_row_by_entity_id(sim); plan=sim.last_birth_allocation
        for pid,cid in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
            g=before.get(int(pid));
            if g is None or int(cid) not in row_by: continue
            group[int(cid)]=g; births[g]+=1
    alive=_alive_rows(sim); final={'A':0,'B':0}
    for r in alive.tolist():
        g=group.get(int(sim.entities.entity_id[r]));
        if g: final[g]+=1
    exp={g:final[g]/half for g in ('A','B')}
    return {'schema':ARM_SCHEMA,'seed':seed,'arm':arm,'variant':variant,'mixed':mixed,'physics':_physics(cfg),'founders':{'A':half,'B':half},'births':births,'final':final,'expansion':exp,
            'B_over_A_birth_ratio':births['B']/births['A'] if births['A'] else 0.0,'B_over_A_final_ratio':final['B']/final['A'] if final['A'] else 0.0,'schedule_exact':exact,'mutation_enabled':False,'shared_runtime_changed':False}

def _worker(j): s,a=j; return s,a,_run_arm(seed=s,arm=a)
def run_panel(*,seeds,arm_dir,max_workers):
    root=Path(arm_dir); root.mkdir(parents=True,exist_ok=True); jobs=[]; done=[]
    for s in seeds:
      for a in ARMS:
       f=root/f'seed_{s}__{a}.json'
       if f.is_file():
        try:
         d=json.loads(f.read_text());
         if d.get('schema')==ARM_SCHEMA and d.get('seed')==s and d.get('arm')==a: done.append(f.name); continue
        except Exception: pass
       jobs.append((s,a))
    new=[]
    with ProcessPoolExecutor(max_workers=max_workers,mp_context=mp.get_context('spawn')) as pool:
      fut={pool.submit(_worker,j):j for j in jobs}
      for x in as_completed(fut):
       s,a,d=x.result(); f=root/f'seed_{s}__{a}.json'; f.write_text(json.dumps(d,indent=2)); new.append(f.name)
    return {'schema':SCHEMA,'seeds':list(seeds),'max_workers':max_workers,'completed_arm_count':len(done)+len(new),'planned_arm_count':len(seeds)*len(ARMS),'newly_completed':sorted(new)}
def assemble_seed(*,seed,arm_dir,output):
    root=Path(arm_dir); arms={a:json.loads((root/f'seed_{seed}__{a}.json').read_text()) for a in ARMS}; diag={}
    for v in VARIANTS:
      m=arms[f'{v}-mixed']; s=arms[f'{v}-sham']; diag[v]={'log_birth_effect':float(np.log(max(m['B_over_A_birth_ratio'],1e-12))-np.log(max(s['B_over_A_birth_ratio'],1e-12))),'log_final_effect':float(np.log(max(m['B_over_A_final_ratio'],1e-12))-np.log(max(s['B_over_A_final_ratio'],1e-12))),'physics':m['physics']}
    out={'schema':SCHEMA,'seed':seed,'arms':arms,'diagnostic':diag}; Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2)); return out

def assemble_formal(*,target_path,source_dir,output):
    t=json.loads(Path(target_path).read_text());
    if t.get('schema')!=TARGET_SCHEMA: raise ValueError('SG-22 target schema mismatch')
    q=t['qualification']; rec=[json.loads((Path(source_dir)/f'source_{s}.json').read_text()) for s in map(int,t['formal_seeds'])]
    compat=[]; increments=[]; birth_increments=[]
    for r in rec:
      L=r['diagnostic']['legacy']; C=r['diagnostic']['conservative-0.63']; T=r['diagnostic']['conservative-0.90']
      compat.append(abs(float(L['log_birth_effect'])-float(C['log_birth_effect']))<=1e-12 and abs(float(L['log_final_effect'])-float(C['log_final_effect']))<=1e-12)
      increments.append(float(T['log_final_effect'])-float(C['log_final_effect'])); birth_increments.append(float(T['log_birth_effect'])-float(C['log_birth_effect']))
    pos=sum(v>0 for v in increments); compat_count=sum(compat); mean_inc=float(np.mean(increments)); mean_birth=float(np.mean(birth_increments))
    compat_ok=compat_count>=int(q['required_compatibility_sources']); provision_ok=compat_ok and pos>=int(q['minimum_positive_final_increment_sources']) and mean_inc>=float(q['minimum_mean_final_log_increment'])
    status='QUALIFIED-DEBIT-CONSERVED-NEWBORN-PROVISIONING-COLD-START-COMPONENT' if provision_ok else ('NOT-QUALIFIED-COMPATIBILITY' if not compat_ok else 'NOT-QUALIFIED-PROVISIONING-SUFFICIENCY')
    out={'schema':ASSESSMENT_SCHEMA,'formal':True,'status':status,'qualified':provision_ok,'compatibility_source_count':compat_count,'positive_final_increment_sources':pos,'mean_incremental_sham_corrected_log_final_effect':mean_inc,'mean_incremental_sham_corrected_log_birth_effect':mean_birth,'per_source':[{'seed':int(r['seed']),'compatibility_exact':compat[i],'incremental_final_effect':increments[i],'incremental_birth_effect':birth_increments[i]} for i,r in enumerate(rec)],'qualification':q,'physics_control':'parent debit=1.4 and eligibility=2.8 conserved; only 0.27 formerly dissipated energy is reallocated to newborn','shared_runtime_changed':False}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2)); return out

def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='cmd',required=True); p=sp.add_parser('arm-panel'); p.add_argument('--seeds',nargs='+',type=int,required=True); p.add_argument('--arm-dir',required=True); p.add_argument('--max-workers',type=int,required=True); q=sp.add_parser('assemble-seed'); q.add_argument('--seed',type=int,required=True); q.add_argument('--arm-dir',required=True); q.add_argument('--output',required=True); f=sp.add_parser('assemble-formal'); f.add_argument('--target',required=True); f.add_argument('--source-dir',required=True); f.add_argument('--output',required=True); a=ap.parse_args(); print(json.dumps(run_panel(seeds=tuple(a.seeds),arm_dir=a.arm_dir,max_workers=a.max_workers) if a.cmd=='arm-panel' else (assemble_seed(seed=a.seed,arm_dir=a.arm_dir,output=a.output) if a.cmd=='assemble-seed' else assemble_formal(target_path=a.target,source_dir=a.source_dir,output=a.output)),indent=2))
if __name__=='__main__': main()
