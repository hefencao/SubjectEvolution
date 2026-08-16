from __future__ import annotations
import argparse, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

TASKS=[(52201,52302,v) for v in range(8)]+[(52202,52301,v) for v in range(8)]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',type=Path,default=Path('.'))
    ap.add_argument('--output-root',type=Path,required=True)
    ap.add_argument('--max-workers',type=int,required=True)
    a=ap.parse_args(); project=a.project.resolve(); out=a.output_root.resolve()
    if a.max_workers<=0: raise ValueError('--max-workers must be positive')
    if out.exists() and any(out.iterdir()): raise RuntimeError('SG-52E output-root must be empty; run the full frozen 16-record panel fresh')
    records=out/'records'; logs=out/'logs'; records.mkdir(parents=True,exist_ok=True); logs.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ); env['PYTHONPATH']=str(project/'src')+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    active=[]; cursor=0
    while cursor<len(TASKS) or active:
        while cursor<len(TASKS) and len(active)<a.max_workers:
            source,eval_seed,v=TASKS[cursor]; cursor+=1; key=f'{source}__v{v}'; scratch=Path(tempfile.mkdtemp(prefix=f'sg52e_{key}_'))
            log=(logs/f'{key}.stderr.log').open('w',encoding='utf-8')
            cmd=[sys.executable,'-m','se.experiments.catalytic_hidden_aperiodic_plasticity_trait_cross_garden_sg52','run-record','--project',str(project),'--source-seed',str(source),'--cross-evaluation-seed',str(eval_seed),'--variant',str(v),'--output',str(records/f'{key}.json'),'--runtime-root',str(scratch)]
            proc=subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log,text=True)
            active.append((key,proc,log,scratch))
        pending=[]
        for key,proc,log,scratch in active:
            rc=proc.poll()
            if rc is None: pending.append((key,proc,log,scratch)); continue
            log.close(); shutil.rmtree(scratch,ignore_errors=True)
            if rc!=0:
                tail=(logs/f'{key}.stderr.log').read_text(encoding='utf-8',errors='replace')[-4000:]
                raise RuntimeError(f'SG-52E worker failed {key}: {tail}')
        active=pending
        if active: time.sleep(0.05)
    if len(list(records.glob('*.json')))!=16: raise RuntimeError('SG-52E requires 16/16 records before assembly')
    subprocess.run([sys.executable,'-m','se.experiments.catalytic_hidden_aperiodic_plasticity_trait_cross_garden_sg52','assemble-development','--project',str(project),'--record-dir',str(records),'--output',str(out/'development_report.json')],cwd=project,env=env,check=True)
if __name__=='__main__': main()
