"""SG-21 conditional lineage fitness of reproduction-positive value.

Controlled diagnostic.  In one shared SG-18 world, acquisition-positive-only
and acquisition+reproduction joint-positive founders compete directly.  Value
mutation is disabled.  An observer-only group label follows actual parent->child
births; it never enters policy, feedback, or lifecycle resolution.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
import argparse, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from .subject_vm_denovo_context_joint_value_formation_sg19 import Parameters, _configured, _configure_graph, EPS
from .subject_vm_context_conditioned_joint_opportunity_sg18 import REP_READOUT_NODE, ACQ_EDGE, REP_EDGE, _apply_opportunities
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from ..runtime.sim import Simulation

SCHEMA="se-subject-vm-reproduction-conditional-lineage-fitness-sg21-study-v1"
ARM_SCHEMA="se-subject-vm-reproduction-conditional-lineage-fitness-sg21-arm-v1"
ARMS=("mixed-acquisition-only-vs-joint-positive","sham-acquisition-only-vs-acquisition-only")
DEVELOPMENT_SEEDS=(31101,31102)
FORMAL_SEEDS=(1842649694,733982751,1204571801,455174328,1632038417,987456201,1324906543,608135977)
TARGET_SCHEMA="se-subject-vm-reproduction-conditional-lineage-fitness-sg21-target-v1"
ASSESSMENT_SCHEMA="se-subject-vm-reproduction-conditional-lineage-fitness-sg21-assessment-v1"


def _run_arm(*,seed:int,arm:str)->dict[str,Any]:
    if arm not in ARMS: raise ValueError(arm)
    p=Parameters(seeds=(seed,)); p.validate()
    cfg=_configured(seed,p,evolve_readout=False)
    sim=Simulation(cfg,Path('/tmp')/f'sg21-{seed}-{arm}',backend='cpu'); sim.freeze_genotype=True
    initial=_alive_rows(sim)
    sim.entities.genotype[initial]=np.float32(0.0); sim.entities.energy[initial]=np.float32(p.initial_energy); sim.entities.integrity[initial]=np.float32(1.0); sim.entities.fertility[initial]=np.float32(0.0); sim.entities.x[initial]=np.float32(0.5); sim.entities.y[initial]=np.float32(0.5)
    _configure_graph(sim,initial,p,controlled_value=True)
    storage=sim.subject_vm.storage; assert storage is not None

    rows=initial.tolist(); half=len(rows)//2
    # Balanced seeded random assignment; identical for mixed and sham at a given seed.
    perm=np.random.default_rng(int(seed) ^ 0x53473231).permutation(len(rows)).tolist()
    group_by_entity:dict[int,str]={}
    group_for_index={int(idx):('A' if rank<half else 'B') for rank,idx in enumerate(perm)}
    for i,row in enumerate(rows):
        group=group_for_index[i]; group_by_entity[int(sim.entities.entity_id[row])]=group
        # A is acquisition-only in both arms.  B is joint-positive only in mixed arm.
        if group=='A' or arm.startswith('sham'):
            storage.node_modulation_gate[int(row),REP_READOUT_NODE]=np.float32(0.0)
    storage.validate_internal()
    founder_counts={'A':half,'B':len(rows)-half}
    birth_counts={'A':0,'B':0}; parent_birth_events={'A':0,'B':0}; schedule_exact=True

    for tick in range(p.horizon_ticks):
        sim.tick=int(tick); _,_,ok=_apply_opportunities(sim,p,tick); schedule_exact &= bool(ok)
        before_group=dict(group_by_entity)
        sim.step()
        row_by_id=_row_by_entity_id(sim); plan=sim.last_birth_allocation
        for parent_id,child_id in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
            g=before_group.get(int(parent_id))
            if g is None or int(child_id) not in row_by_id: continue
            group_by_entity[int(child_id)]=g; birth_counts[g]+=1; parent_birth_events[g]+=1

    alive=_alive_rows(sim); final={'A':0,'B':0}; acq_edge={'A':[],'B':[]}; rep_edge={'A':[],'B':[]}; rep_gate={'A':[],'B':[]}
    for row in alive.tolist():
        eid=int(sim.entities.entity_id[row]); g=group_by_entity.get(eid)
        if g is None: continue
        final[g]+=1; acq_edge[g].append(float(storage.edge_learned_forward_gate_delta[row,ACQ_EDGE])); rep_edge[g].append(float(storage.edge_learned_forward_gate_delta[row,REP_EDGE])); rep_gate[g].append(float(storage.node_modulation_gate[row,REP_READOUT_NODE]))
    def mean(x:list[float])->float: return float(np.mean(x)) if x else 0.0
    expansion={g:float(final[g]/founder_counts[g]) for g in ('A','B')}
    return {
      'schema':ARM_SCHEMA,'seed':seed,'arm':arm,'schedule_exact':schedule_exact,'founder_counts':founder_counts,
      'birth_counts':birth_counts,'final_alive_by_group':final,'final_expansion_by_group':expansion,
      'B_over_A_final_expansion_ratio':float(expansion['B']/expansion['A']) if expansion['A'] else 0.0,
      'B_over_A_birth_ratio':float(birth_counts['B']/birth_counts['A']) if birth_counts['A'] else 0.0,
      'final_mean_acquisition_edge_delta':{g:mean(acq_edge[g]) for g in ('A','B')},
      'final_mean_reproduction_edge_delta':{g:mean(rep_edge[g]) for g in ('A','B')},
      'final_mean_reproduction_readout_gate':{g:mean(rep_gate[g]) for g in ('A','B')},
      'mutation_enabled':False,'observer_group_affects_subject':False,'shared_runtime_changed':False,
    }


def _worker(j:tuple[int,str])->tuple[int,str,dict[str,Any]]: s,a=j; return s,a,_run_arm(seed=s,arm=a)
def run_panel(*,seeds:tuple[int,...],arm_dir:str|Path,max_workers:int)->dict[str,Any]:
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

def assemble_seed(*,seed:int,arm_dir:str|Path,output:str|Path)->dict[str,Any]:
    root=Path(arm_dir); arms={a:json.loads((root/f'seed_{seed}__{a}.json').read_text()) for a in ARMS}; m=arms[ARMS[0]]; s=arms[ARMS[1]]
    out={'schema':SCHEMA,'seed':seed,'arms':arms,'diagnostic':{
      'mixed_B_over_A_expansion':m['B_over_A_final_expansion_ratio'],'mixed_B_over_A_births':m['B_over_A_birth_ratio'],
      'sham_B_over_A_expansion':s['B_over_A_final_expansion_ratio'],'sham_B_over_A_births':s['B_over_A_birth_ratio'],
      'difference_in_log_expansion':float(np.log(max(m['B_over_A_final_expansion_ratio'],1e-12))-np.log(max(s['B_over_A_final_expansion_ratio'],1e-12))),
      'difference_in_log_births':float(np.log(max(m['B_over_A_birth_ratio'],1e-12))-np.log(max(s['B_over_A_birth_ratio'],1e-12))),
    }}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2)); return out


def assemble_formal(*,target_path:str|Path,source_dir:str|Path,output:str|Path)->dict[str,Any]:
    target=json.loads(Path(target_path).read_text())
    if target.get('schema')!=TARGET_SCHEMA: raise ValueError('SG-21 target schema mismatch')
    q=dict(target['qualification']); rec=[]
    for seed in map(int,target['formal_seeds']): rec.append(json.loads((Path(source_dir)/f'source_{seed}.json').read_text()))
    b=[float(r['diagnostic']['difference_in_log_births']) for r in rec]; e=[float(r['diagnostic']['difference_in_log_expansion']) for r in rec]
    bpos=sum(v>0 for v in b); epos=sum(v>0 for v in e); bmean=float(np.mean(b)); emean=float(np.mean(e))
    birth_ok=bool(bpos>=int(q['minimum_positive_birth_effect_sources']) and bmean>=float(q['minimum_mean_log_birth_effect']))
    fitness_ok=bool(birth_ok and epos>=int(q['minimum_positive_expansion_effect_sources']) and emean>=float(q['minimum_mean_log_expansion_effect']))
    if fitness_ok: status='QUALIFIED-REPRODUCTION-CONDITIONAL-LINEAGE-FITNESS'
    elif birth_ok: status='NOT-QUALIFIED-REPRODUCTION-MARGINAL-LINEAGE-FITNESS-DESPITE-BIRTH-LEVERAGE'
    else: status='NOT-QUALIFIED-REPRODUCTION-PROXIMATE-BIRTH-LEVERAGE'
    out={'schema':ASSESSMENT_SCHEMA,'formal':True,'status':status,'qualified':fitness_ok,'proximate_birth_leverage_qualified':birth_ok,
         'positive_birth_effect_sources':bpos,'positive_expansion_effect_sources':epos,'mean_sham_corrected_log_birth_effect':bmean,'mean_sham_corrected_log_expansion_effect':emean,
         'per_source':[{'seed':int(r['seed']),'log_birth_effect':float(r['diagnostic']['difference_in_log_births']),'log_expansion_effect':float(r['diagnostic']['difference_in_log_expansion'])} for r in rec],
         'qualification':q,'interpretation_boundary':'controlled mixed-lineage diagnostic only; group label is observer-only; no mutation or reward', 'shared_runtime_changed':False}
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2)); return out

def main()->None:
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='cmd',required=True)
    p=sp.add_parser('arm-panel'); p.add_argument('--seeds',nargs='+',type=int,required=True); p.add_argument('--arm-dir',required=True); p.add_argument('--max-workers',type=int,required=True)
    q=sp.add_parser('assemble-seed'); q.add_argument('--seed',type=int,required=True); q.add_argument('--arm-dir',required=True); q.add_argument('--output',required=True)
    f=sp.add_parser('assemble-formal'); f.add_argument('--target',required=True); f.add_argument('--source-dir',required=True); f.add_argument('--output',required=True)
    a=ap.parse_args()
    if a.cmd=='arm-panel': print(json.dumps(run_panel(seeds=tuple(a.seeds),arm_dir=a.arm_dir,max_workers=a.max_workers),indent=2))
    elif a.cmd=='assemble-seed': print(json.dumps(assemble_seed(seed=a.seed,arm_dir=a.arm_dir,output=a.output),indent=2))
    else: print(json.dumps(assemble_formal(target_path=a.target,source_dir=a.source_dir,output=a.output),indent=2))
if __name__=='__main__': main()
