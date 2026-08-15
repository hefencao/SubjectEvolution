from __future__ import annotations
import argparse,json,os,subprocess,sys,time
from pathlib import Path

MOD='se.experiments.subject_vm_thought_attribution_catalytic_selection_bridge_formal_sg47'

def main()->None:
    ap=argparse.ArgumentParser(description='SG-47 fresh-process formal operator')
    ap.add_argument('--project',type=Path,default=Path('.'));ap.add_argument('--target',type=Path,required=True);ap.add_argument('--output-root',type=Path,required=True);ap.add_argument('--max-workers',type=int,required=True)
    args=ap.parse_args();
    if args.max_workers<1: raise ValueError('--max-workers must be positive')
    project=args.project.resolve();target=args.target.resolve();out=args.output_root.resolve();(out/'records').mkdir(parents=True,exist_ok=True);(out/'runtime').mkdir(parents=True,exist_ok=True);(out/'logs').mkdir(parents=True,exist_ok=True)
    env=dict(os.environ);env['PYTHONPATH']=str(project/'src')+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    subprocess.run([sys.executable,'-m',MOD,'verify-target','--project',str(project),'--target',str(target)],cwd=project,env=env,check=True)
    payload=json.loads(target.read_text(encoding='utf-8'));tasks=[(int(seed),mode) for seed in payload['formal_seeds'] for mode in ('identity','zero-content-control')]
    active=[];cursor=0
    while cursor<len(tasks) or active:
        while cursor<len(tasks) and len(active)<args.max_workers:
            seed,mode=tasks[cursor];cursor+=1;key=f'{seed}__{mode}';record=out/'records'/f'{key}.json'
            if record.exists(): continue
            runtime=out/'runtime'/key
            if runtime.exists(): import shutil;shutil.rmtree(runtime)
            log=(out/'logs'/f'{key}.stderr.log').open('w',encoding='utf-8')
            cmd=[sys.executable,'-m',MOD,'run-world','--project',str(project),'--target',str(target),'--seed',str(seed),'--thought-mode',mode,'--output',str(record),'--runtime-root',str(runtime)]
            active.append((key,subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log,text=True),log))
        remaining=[]
        for key,proc,log in active:
            rc=proc.poll()
            if rc is None: remaining.append((key,proc,log));continue
            log.close()
            if rc!=0:
                tail=(out/'logs'/f'{key}.stderr.log').read_text(encoding='utf-8')[-4000:]
                raise RuntimeError(f'SG-47 formal world failed {key}: {tail}')
        active=remaining
        if active: time.sleep(0.1)
    subprocess.run([sys.executable,'-m',MOD,'assemble','--project',str(project),'--target',str(target),'--record-dir',str(out/'records'),'--output-root',str(out)],cwd=project,env=env,check=True)

if __name__=='__main__':main()
