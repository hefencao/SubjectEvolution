#!/usr/bin/env python3
"""Run the frozen SG-52F 2-source x 2-recoding panel in fresh processes."""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
from pathlib import Path
import subprocess
import sys


def _job(project: str, output_root: str, seed: int, recoding: str) -> tuple[int, str, int, str]:
    root=Path(output_root); records=root/'records'; logs=root/'logs'; runtime=root/'runtime'/f'{seed}__{recoding}'
    records.mkdir(parents=True,exist_ok=True); logs.mkdir(parents=True,exist_ok=True); runtime.mkdir(parents=True,exist_ok=True)
    out=records/f'{seed}__{recoding}.json'; err=logs/f'{seed}__{recoding}.stderr.log'
    env=dict(os.environ); env['PYTHONPATH']=str(Path(project)/'src')
    cmd=[sys.executable,'-m','se.experiments.catalytic_hidden_aperiodic_graph_owned_value_locus_sg52','record','--seed',str(seed),'--recoding',recoding,'--output-root',str(runtime),'--output',str(out)]
    with err.open('wb') as fh:
        result=subprocess.run(cmd,cwd=project,env=env,stdout=subprocess.PIPE,stderr=fh,check=False)
    return seed,recoding,result.returncode,result.stdout.decode('utf-8','replace')


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--project',type=Path,default=Path('.')); ap.add_argument('--output-root',type=Path,required=True); ap.add_argument('--max-workers',type=int,default=4)
    args=ap.parse_args(); project=args.project.resolve(); root=args.output_root.resolve()
    if root.exists() and any(root.iterdir()): raise SystemExit('SG-52F requires an empty output root; partial resume is forbidden')
    root.mkdir(parents=True,exist_ok=True)
    jobs=[(52401,'rest-contained'),(52401,'signal-contained'),(52402,'rest-contained'),(52402,'signal-contained')]
    failures=[]
    with ProcessPoolExecutor(max_workers=min(max(1,args.max_workers),len(jobs))) as pool:
        futs=[pool.submit(_job,str(project),str(root),seed,recoding) for seed,recoding in jobs]
        for fut in as_completed(futs):
            seed,recoding,code,stdout=fut.result(); print(stdout,end='')
            if code: failures.append((seed,recoding,code))
    if failures: raise SystemExit(f'SG-52F record failures: {failures}')
    env=dict(os.environ); env['PYTHONPATH']=str(project/'src')
    subprocess.run([sys.executable,'-m','se.experiments.catalytic_hidden_aperiodic_graph_owned_value_locus_sg52','assemble-development','--record-dir',str(root/'records'),'--output',str(root/'development_report.json')],cwd=project,env=env,check=True)

if __name__=='__main__': main()
