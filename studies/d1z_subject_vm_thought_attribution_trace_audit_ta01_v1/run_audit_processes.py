#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

MODULE='se.experiments.subject_vm_thought_attribution_trace_audit_ta01'
STUDY=Path('studies/d1z_subject_vm_thought_attribution_trace_audit_ta01_v1')

def _task(args):
    project,target,root,seed,world,recoding=args
    out=root/'records'/f'{seed}__{world}__{recoding}.json'
    if out.is_file(): return ('skip',out.name)
    runtime=root/'runtime'/f'{seed}__{world}__{recoding}'
    cmd=[sys.executable,'-m',MODULE,'record','--project',str(project),'--target',str(target),'--seed',str(seed),'--world',world,'--recoding',recoding,'--runtime-dir',str(runtime),'--output',str(out)]
    env=dict(os.environ); env['PYTHONPATH']=str(project/'src')
    subprocess.run(cmd,cwd=project,env=env,check=True,stdout=subprocess.DEVNULL)
    return ('done',out.name)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=('run','status','pack-final')); ap.add_argument('--project',type=Path,default=Path('.')); ap.add_argument('--output-root',type=Path,required=True); ap.add_argument('--max-workers',type=int,default=8)
    a=ap.parse_args(); project=a.project.resolve(); root=a.output_root.resolve(); target=project/STUDY/'target.json'; root.mkdir(parents=True,exist_ok=True); (root/'records').mkdir(exist_ok=True)
    env=dict(os.environ); env['PYTHONPATH']=str(project/'src')
    verified=json.loads(subprocess.check_output([sys.executable,'-m',MODULE,'verify-target','--project',str(project),'--target',str(target)],cwd=project,env=env,text=True))
    t=json.loads(target.read_text())
    tasks=[(project,target,root,int(seed),world,rec) for seed in t['seeds'] for world in t['worlds'] for rec in t['recodings']]
    if a.command=='status':
        complete=sum((root/'records'/f'{seed}__{world}__{rec}.json').is_file() for _,_,_,seed,world,rec in tasks); print(json.dumps({'target':verified,'complete_records':complete,'expected_records':len(tasks)},indent=2)); return
    if a.command=='run':
        with ProcessPoolExecutor(max_workers=max(1,a.max_workers)) as ex:
            futs=[ex.submit(_task,x) for x in tasks]
            for f in as_completed(futs): f.result()
        subprocess.run([sys.executable,'-m',MODULE,'assemble','--project',str(project),'--target',str(target),'--record-dir',str(root/'records'),'--output',str(root/'trace_audit_report.json')],cwd=project,env=env,check=True,stdout=subprocess.DEVNULL)
        print(f"OK: TA-01 {len(tasks)}/{len(tasks)} records complete")
        return
    if not (root/'trace_audit_report.json').is_file(): raise SystemExit('TA-01 report missing; run complete audit first')
    import zipfile
    out=root.parent/(root.name+'_final.zip')
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.write(target,'target.json'); z.write(root/'trace_audit_report.json','trace_audit_report.json')
        for p in sorted((root/'records').glob('*.json')): z.write(p,'records/'+p.name)
    print(out)
if __name__=='__main__': main()
