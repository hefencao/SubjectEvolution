from __future__ import annotations
import argparse,json,os,subprocess,sys,time,shutil
from pathlib import Path
from se.experiments.subject_vm_original_attribution_step_normalization_sg41 import FORMAL_ARMS
from se.experiments.subject_vm_original_thought_attribution_sg38 import WORLDS,RECODINGS

def main():
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path('.'));p.add_argument('--target',type=Path,required=True);p.add_argument('--output-root',type=Path,required=True);p.add_argument('--max-workers',type=int,required=True);a=p.parse_args()
 project=a.project.resolve();target=a.target.resolve();out=a.output_root.resolve();env=dict(os.environ);env['PYTHONPATH']=str(project/'src')+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
 subprocess.run([sys.executable,'-m','se.experiments.subject_vm_original_attribution_step_normalization_sg41','verify-target','--project',str(project),'--target',str(target)],cwd=project,env=env,check=True)
 d=json.loads(target.read_text());tasks=[(int(s),w,r,arm) for s in d['formal_seeds'] for w in WORLDS for r in RECODINGS for arm in FORMAL_ARMS];(out/'records').mkdir(parents=True,exist_ok=True);(out/'runtime').mkdir(parents=True,exist_ok=True)
 active=[];i=0
 while i<len(tasks) or active:
  while i<len(tasks) and len(active)<a.max_workers:
   s,w,r,arm=tasks[i];i+=1;key=f'{s}__{w}__{r}__{arm}';path=out/'records'/f'{key}.json'
   if path.exists():continue
   rt=out/'runtime'/key
   if rt.exists():shutil.rmtree(rt)
   cmd=[sys.executable,'-m','se.experiments.subject_vm_original_attribution_step_normalization_sg41','run-formal-record','--project',str(project),'--target',str(target),'--output-root',str(out),'--seed',str(s),'--world',w,'--recoding',r,'--formal-arm',arm]
   active.append((key,subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)))
  remain=[]
  for key,proc in active:
   rc=proc.poll()
   if rc is None:remain.append((key,proc));continue
   err=proc.stderr.read() if proc.stderr else ''
   if rc:raise RuntimeError(f'{key} failed: {err[-4000:]}')
  active=remain
  if active:time.sleep(.05)
 subprocess.run([sys.executable,'-m','se.experiments.subject_vm_original_attribution_step_normalization_sg41','assemble-formal','--project',str(project),'--target',str(target),'--output-root',str(out)],cwd=project,env=env,check=True)
if __name__=='__main__':main()
