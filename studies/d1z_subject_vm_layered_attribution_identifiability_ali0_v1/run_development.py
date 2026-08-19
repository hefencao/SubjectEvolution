#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments import subject_vm_layered_attribution_identifiability as exp

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',type=Path,default=Path('.'))
    ap.add_argument('--target',type=Path,required=True)
    ap.add_argument('--output-root',type=Path,required=True)
    ap.add_argument('--max-workers',type=int,required=True)
    ap.add_argument('--overwrite',action='store_true')
    a=ap.parse_args()
    if a.max_workers < 1: raise ValueError('--max-workers must be >=1')
    exp.verify_target(project=a.project,target=a.target)
    worker=Path(__file__).with_name('run_record.py')
    jobs=[(seed,w,r,arm) for seed in exp.DEVELOPMENT_SEEDS for w in exp.WORLDS for r in exp.RECODINGS for arm in exp.ARMS]
    def one(job):
        seed,w,r,arm=job
        cmd=[sys.executable,str(worker),'--project',str(a.project),'--target',str(a.target),'--output-root',str(a.output_root),'--seed',str(seed),'--world',w,'--recoding',r,'--arm',arm]
        if a.overwrite: cmd.append('--overwrite')
        return subprocess.run(cmd,check=True,text=True,capture_output=True).stdout.strip()
    with ThreadPoolExecutor(max_workers=a.max_workers) as pool:
        for line in pool.map(one,jobs): print(line,flush=True)
    report=exp.assemble(project=a.project,target=a.target,raw_root=a.output_root/'raw',output=a.output_root/'development_report.json')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__': main()
