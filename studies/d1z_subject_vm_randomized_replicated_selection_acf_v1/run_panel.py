"""Process-isolated orchestrator for frozen 48-arm randomized ACF panel."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,time
from pathlib import Path
STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1];sys.path.insert(0,str(STUDY))
from contract import ASSIGNMENTS,BLOCKS,MECHANISMS,RESULT_SUBDIR,verify_target
def resolve_max_workers(r:int,n:int)->int:
 if r not in (0,16):raise ValueError('--max-workers must be exactly 0 or 16')
 return min(16,n) if r==16 else max(1,min(16,int(os.cpu_count() or 1),n))
def jobs():return [(b['id'],a,m) for b in BLOCKS for a in ASSIGNMENTS for m in MECHANISMS]
def run_panel(*,target:Path,output_root:Path,log_dir:Path,max_workers:int):
 verify_target(project=PROJECT,target=target)
 if output_root.name!=RESULT_SUBDIR:raise ValueError('wrong output root')
 if output_root.exists() or log_dir.exists():raise FileExistsError('single-use output/log root')
 output_root.mkdir(parents=True);log_dir.mkdir(parents=True);js=jobs();workers=resolve_max_workers(max_workers,len(js));pending=list(js);active={};done=[]
 def start(j):
  b,a,m=j;o=(log_dir/f'{b}__{a}__{m}.stdout.log').open('w');e=(log_dir/f'{b}__{a}__{m}.stderr.log').open('w');cmd=[sys.executable,str(STUDY/'run_probe.py'),'--target',str(target),'--output-root',str(output_root),'--block',b,'--assignment',a,'--mechanism',m];active[j]=(subprocess.Popen(cmd,cwd=PROJECT,stdout=o,stderr=e,text=True),o,e)
 try:
  while pending or active:
   while pending and len(active)<workers:start(pending.pop(0))
   fin=[]
   for j,(p,o,e) in list(active.items()):
    rc=p.poll()
    if rc is None:continue
    o.close();e.close();fin.append(j)
    if rc:
     for oj,(op,oo,oe) in active.items():
      if oj!=j and op.poll() is None:op.terminate()
     for oj,(op,oo,oe) in active.items():
      if oj==j:continue
      try:op.wait(timeout=10)
      except subprocess.TimeoutExpired:op.kill();op.wait()
      if not oo.closed:oo.close()
      if not oe.closed:oe.close()
     raise RuntimeError(f'arm {j} failed rc={rc}; active children terminated; partials preserved')
    done.append(j)
   for j in fin:active.pop(j,None)
   if not fin:time.sleep(.2)
 finally:
  for j,(p,o,e) in list(active.items()):
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   if not o.closed:o.close()
   if not e.closed:e.close()
 partials=list(output_root.glob('_partial_*'));reports=[output_root/f'{b}__{a}__{m}'/'observation_report.json' for b,a,m in js]
 if partials or not all(x.is_file() for x in reports):raise RuntimeError('completeness gate failed; assessment forbidden')
 return {'status':'raw_arms_complete_assessment_not_run','requested_max_workers':max_workers,'resolved_max_workers':workers,'completed_arms':len(done),'arm_reports':len(reports),'partial_arms':0}
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--output-root',required=True,type=Path);p.add_argument('--log-dir',required=True,type=Path);p.add_argument('--max-workers',required=True,type=int,choices=(0,16));a=p.parse_args();print(json.dumps(run_panel(target=a.target.resolve(),output_root=a.output_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=a.max_workers)))
if __name__=='__main__':main()
