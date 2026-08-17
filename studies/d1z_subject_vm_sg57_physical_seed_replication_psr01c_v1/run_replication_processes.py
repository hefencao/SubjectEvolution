#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,os,subprocess,sys,zipfile
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
MODULE='se.experiments.subject_vm_sg57_physical_seed_replication_psr01c'; ASSESS='se.analysis.subject_vm_sg57_physical_seed_replication_assessor_psr01c'; STUDY=Path('studies/d1z_subject_vm_sg57_physical_seed_replication_psr01c_v1')
def _run(a):
 project,target,root,seed,rep,cls,world,rec=a; out=root/'records'/f'{seed}__r{rep}__{cls}__{world}__{rec}.json'
 if out.is_file(): return out.name
 runtime=root/'runtime'/out.stem; cmd=[sys.executable,'-m',MODULE,'class-record','--project',str(project),'--target',str(target),'--selection-seed',str(seed),'--replicate',str(rep),'--sign-class',cls,'--world',world,'--recoding',rec,'--runtime-dir',str(runtime),'--output',str(out)]; env=dict(os.environ);env['PYTHONPATH']=str(project/'src');subprocess.run(cmd,cwd=project,env=env,check=True,stdout=subprocess.DEVNULL);return out.name
def tasks(project,target,root):
 t=json.loads(target.read_text());out=[]
 for s in t['sources']:
  for rep,_ in enumerate(s['fresh_physical_seeds']):
   for cls in [x['sign_class'] for x in s['sign_classes']]:
    for w in t['worlds']:
     for r in t['recodings']:out.append((project,target,root,int(s['selection_seed']),rep,cls,w,r))
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=('run','status','pack-final'));ap.add_argument('--project',type=Path,default=Path('.'));ap.add_argument('--output-root',type=Path,required=True);ap.add_argument('--max-workers',type=int,default=12);a=ap.parse_args();project=a.project.resolve();root=a.output_root.resolve();target=project/STUDY/'target.json';root.mkdir(parents=True,exist_ok=True);(root/'records').mkdir(exist_ok=True);env=dict(os.environ);env['PYTHONPATH']=str(project/'src');subprocess.run([sys.executable,'-m',MODULE,'verify-target','--project',str(project),'--target',str(target)],cwd=project,env=env,check=True,stdout=subprocess.DEVNULL);ts=tasks(project,target,root)
 if a.command=='status': print(json.dumps({'complete_records':len(list((root/'records').glob('*.json'))),'expected_records':len(ts)},indent=2));return
 if a.command=='run':
  with ProcessPoolExecutor(max_workers=max(1,a.max_workers)) as ex:
   for f in as_completed([ex.submit(_run,x) for x in ts]):f.result()
  subprocess.run([sys.executable,'-m',ASSESS,'--target',str(target),'--record-dir',str(root/'records'),'--output',str(root/'independent_assessment.json')],cwd=project,env=env,check=True,stdout=subprocess.DEVNULL);(root/'execution.json').write_text(json.dumps({'schema':'se-sg57-psr01c-execution-v1','status':'COMPLETE','target_sha256':json.loads(target.read_text())['canonical_sha256'],'record_count':len(ts)},indent=2)+'\n');print(f'OK: PSR-01C {len(ts)}/{len(ts)} records complete');return
 for p in (root/'independent_assessment.json',root/'execution.json'):
  if not p.is_file(): raise SystemExit('PSR-01C incomplete')
 out=root.parent/(root.name+'_final.zip')
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.write(target,'target.json');z.write(root/'independent_assessment.json','independent_assessment.json');z.write(root/'execution.json','execution.json')
  for p in sorted((root/'records').glob('*.json')):z.write(p,'records/'+p.name)
 print(out)
if __name__=='__main__':main()
