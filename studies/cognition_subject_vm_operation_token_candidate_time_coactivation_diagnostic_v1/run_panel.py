from __future__ import annotations
import argparse,hashlib,json,os,subprocess,sys,time
from dataclasses import asdict
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
sys.path[:0]=[str(PROJECT/'src'),str(STUDY)]
from contract import EXECUTION_SCHEMA,LOG_ROOT,MAX_WORLD_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,WORLD_STEPS,csha,verify_target
from pipeline import close,prime_standing,world_config
from recorder import AggregateRecorder
from se.runtime.sim import Simulation

def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def run_seed(*,target:Path,result_root:Path,seed:int)->dict[str,Any]:
 info=verify_target(target)
 if result_root.resolve()!=RESULT_ROOT.resolve():raise ValueError('run-seed requires frozen result root')
 if seed not in SEEDS:raise ValueError('seed outside frozen panel')
 final=result_root/f'seed_{seed}';partial=result_root/f'_partial_seed_{seed}'
 if final.exists() or partial.exists():raise FileExistsError('seed output exists; no rerun')
 partial.mkdir(parents=True);idx=SEEDS.index(seed);sim=Simulation(world_config(seed,WORLD_STEPS),partial/'world',backend='cpu');initial=np.flatnonzero(sim.entities.alive).astype(np.int32)
 if initial.size!=24:raise RuntimeError(f'frozen founder count drift: {initial.size}')
 standing=prime_standing(sim,initial,seed=seed,source_index=idx);rec=AggregateRecorder(sim.subject_vm);rec.install()
 try:
  for _ in range(WORLD_STEPS):sim.step()
  if int(sim.tick)!=WORLD_STEPS:raise RuntimeError('fixed world horizon drift')
  payload=rec.payload();topology={k:int(v) if isinstance(v,int) else v for k,v in asdict(sim.subject_vm.topology_evolution_accounting).items()};alive=int(np.count_nonzero(sim.entities.alive))
 finally:rec.restore();close(sim)
 record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'source_index':idx,'standing':standing,'world_topology_accounting':topology,'world_steps':WORLD_STEPS,'fixed_window_complete':True,'final_alive_count':alive,'aggregate':payload,'full_node_tapes_persisted':False,'stable_row_or_subject_ids_persisted':False,'scientific_assessment_performed':False,'stage_loss_classified':False,'seed_replacement_used':False,'window_extension_used':False,'selection_qualification':False,'V7_authorized':False}
 record['record_sha256']=csha(record);(partial/'seed_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n');partial.rename(final);return record

def launch_panel(*,target:Path,result_root:Path,log_dir:Path,max_workers:int)->dict[str,Any]:
 info=verify_target(target)
 if result_root.resolve()!=RESULT_ROOT.resolve() or log_dir.resolve()!=LOG_ROOT.resolve():raise ValueError('frozen roots required')
 if max_workers not in (0,16):raise ValueError('max-workers must be 0 or 16')
 if result_root.exists() or log_dir.exists():raise FileExistsError('formal root exists; no rerun')
 result_root.mkdir(parents=True);log_dir.mkdir(parents=True);workers=len(SEEDS) if max_workers==0 else 16;pending=list(SEEDS);active={};done=[];failure=None;script=Path(__file__).resolve()
 while pending or active:
  while pending and len(active)<workers and failure is None:
   seed=pending.pop(0);out=(log_dir/f'seed_{seed}.stdout.log').open('w');err=(log_dir/f'seed_{seed}.stderr.log').open('w');proc=subprocess.Popen([sys.executable,str(script),'run-seed','--target',str(target),'--result-root',str(result_root),'--seed',str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True);active[seed]=(proc,out,err)
  time.sleep(.2)
  for seed,(proc,out,err) in list(active.items()):
   rc=proc.poll()
   if rc is None:continue
   out.close();err.close();del active[seed]
   if rc!=0 and failure is None:failure=(seed,rc)
   else:done.append(seed)
  if failure is not None:
   for proc,out,err in active.values():proc.terminate();out.close();err.close()
   raise RuntimeError(f'child failed: {failure}')
 sources=[]
 for seed in SEEDS:
  p=result_root/f'seed_{seed}/seed_result.json';d=json.loads(p.read_text());r=d.pop('record_sha256')
  if csha(d)!=r:raise RuntimeError(f'seed record canonical drift: {seed}')
  d['record_sha256']=r;sources.append(d)
 raw={'schema':EXECUTION_SCHEMA,'target_sha256':info['target_sha256'],'source_count':len(sources),'world_steps':sum(int(x['world_steps']) for x in sources),'sources':sources,'requested_max_workers':max_workers,'resolved_max_workers':workers,'scientific_assessment_performed':False,'stage_loss_classified':False,'automatic_resume_rerun_overwrite':False,'selection_qualification':False,'V7_authorized':False}
 if raw['source_count']!=32 or raw['world_steps']!=MAX_WORLD_STEPS:raise RuntimeError('panel completeness drift')
 raw['canonical_sha256']=csha(raw);(result_root/'raw.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n');return raw

def main():
 ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='cmd',required=True);a=sp.add_parser('run-seed');a.add_argument('--target',type=Path,required=True);a.add_argument('--result-root',type=Path,required=True);a.add_argument('--seed',type=int,required=True);b=sp.add_parser('run-panel');b.add_argument('--target',type=Path,required=True);b.add_argument('--result-root',type=Path,required=True);b.add_argument('--log-dir',type=Path,required=True);b.add_argument('--max-workers',type=int,default=16);ns=ap.parse_args()
 v=run_seed(target=ns.target,result_root=ns.result_root,seed=ns.seed) if ns.cmd=='run-seed' else launch_panel(target=ns.target,result_root=ns.result_root,log_dir=ns.log_dir,max_workers=ns.max_workers);print(json.dumps({'schema':v['schema'],'canonical_sha256':v.get('canonical_sha256') or v.get('record_sha256'),'source_count':v.get('source_count'),'world_steps':v.get('world_steps')}))
if __name__=='__main__':main()
