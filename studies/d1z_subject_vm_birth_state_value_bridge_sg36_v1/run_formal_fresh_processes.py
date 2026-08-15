#!/usr/bin/env python3
"""Run the frozen SG-36 formal panel in fresh Python arm processes."""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',default='.')
    ap.add_argument('--target',required=True)
    ap.add_argument('--output-root',required=True)
    ap.add_argument('--max-workers',type=int,required=True)
    ap.add_argument('--overwrite',action='store_true')
    args=ap.parse_args()
    project=Path(args.project).resolve(); target=(project/args.target).resolve() if not Path(args.target).is_absolute() else Path(args.target)
    root=Path(args.output_root).resolve(); arms_dir=root/'arms'; arms_dir.mkdir(parents=True,exist_ok=True)
    env=None
    verify=subprocess.run([sys.executable,'-m','se.experiments.subject_vm_birth_state_value_bridge_sg36','verify-target','--target',str(target)],cwd=project,text=True,capture_output=True)
    if verify.returncode: print(verify.stdout); print(verify.stderr,file=sys.stderr); return verify.returncode
    t=json.loads(target.read_text(encoding='utf-8'))
    jobs=[]; completed=[]
    for seed in [int(v) for v in t['formal_seeds']]:
        for placement in [int(v) for v in t['placements']]:
            for arm in t['arms']:
                out=arms_dir/f'seed_{seed}__placement_{placement}__{arm}.json'
                if out.is_file() and not args.overwrite:
                    try:
                        d=json.loads(out.read_text(encoding='utf-8'))
                        if d.get('schema')=='se-subject-vm-birth-state-value-bridge-sg36-arm-v1' and int(d.get('seed',-1))==seed and int(d.get('placement_index',-1))==placement and d.get('arm')==arm:
                            completed.append(out.name); continue
                    except Exception: pass
                jobs.append((seed,placement,arm,out))
    def run(job):
        seed,placement,arm,out=job
        cmd=[sys.executable,'-m','se.experiments.subject_vm_birth_state_value_bridge_sg36','run-arm','--seed',str(seed),'--placement',str(placement),'--arm',arm,'--output',str(out)]
        proc=subprocess.run(cmd,cwd=project,text=True,capture_output=True)
        runtime_dir=arms_dir/f'.runtime_{seed}_{placement}_{arm}'
        if runtime_dir.exists(): shutil.rmtree(runtime_dir,ignore_errors=True)
        if proc.returncode:
            raise RuntimeError(f'SG-36 arm failed {seed}/{placement}/{arm}: {proc.stdout}\n{proc.stderr}')
        d=json.loads(out.read_text(encoding='utf-8'))
        if d.get('schema')!='se-subject-vm-birth-state-value-bridge-sg36-arm-v1' or int(d['seed'])!=seed or int(d['placement_index'])!=placement or d['arm']!=arm:
            raise RuntimeError('SG-36 completed arm identity mismatch')
        return out.name
    if jobs:
        workers=max(1,min(int(args.max_workers),len(jobs)))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures={pool.submit(run,j):j for j in jobs}
            for fut in as_completed(futures):
                completed.append(fut.result())
                print(json.dumps({'completed':len(completed),'total':len(t['formal_seeds'])*len(t['placements'])*len(t['arms'])},ensure_ascii=False),flush=True)
    expected=len(t['formal_seeds'])*len(t['placements'])*len(t['arms'])
    if len(completed)!=expected: raise RuntimeError(f'SG-36 formal incomplete: {len(completed)}/{expected}')
    execution={'schema':'se-subject-vm-birth-state-value-bridge-sg36-execution-v1','target_sha256':t['target_sha256'],'expected_worlds':expected,'completed_worlds':len(completed),'max_workers':int(args.max_workers),'arm_files':sorted(completed)}
    (root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2),encoding='utf-8')
    assemble=subprocess.run([sys.executable,'-m','se.experiments.subject_vm_birth_state_value_bridge_sg36','assemble-formal','--target',str(target),'--arm-dir',str(arms_dir),'--report',str(root/'sg36_formal_report.json'),'--assessment',str(root/'sg36_formal_assessment.json')],cwd=project,text=True,capture_output=True)
    print(assemble.stdout,end='')
    if assemble.returncode: print(assemble.stderr,file=sys.stderr); return assemble.returncode
    return 0

if __name__=='__main__': raise SystemExit(main())
