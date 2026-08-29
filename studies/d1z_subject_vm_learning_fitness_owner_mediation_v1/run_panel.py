"""Process-isolated single-use runner for the frozen stable-owner mediation panel."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(STUDY))
from contract import CONDITIONS,PANEL_SEEDS,RESULT_SUBDIR,verify_target


def resolve_max_workers(requested:int)->int:
    if requested not in (0,16):
        raise ValueError("--max-workers must be exactly 0 (auto) or 16 (explicit cap)")
    return min(16,len(PANEL_SEEDS)) if requested==16 else max(1,min(16,int(os.cpu_count() or 1),len(PANEL_SEEDS)))


def run_panel(*,target:Path,output_root:Path,log_dir:Path,max_workers:int)->dict[str,int|str]:
    verify_target(project=PROJECT,target=target)
    if output_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    if output_root.exists(): raise FileExistsError("result root exists; panel single-use")
    if log_dir.exists(): raise FileExistsError("log dir exists")
    output_root.mkdir(parents=True); log_dir.mkdir(parents=True)
    workers=resolve_max_workers(max_workers); pending=list(PANEL_SEEDS); active={}; completed=[]
    def start(seed:int)->None:
        out=(log_dir/f"seed_{seed}.stdout.log").open('w',encoding='utf-8'); err=(log_dir/f"seed_{seed}.stderr.log").open('w',encoding='utf-8')
        cmd=[sys.executable,str(STUDY/'run_probe.py'),'--target',str(target),'--output-root',str(output_root),'--seed',str(seed)]
        proc=subprocess.Popen(cmd,cwd=PROJECT,stdout=out,stderr=err,text=True); active[seed]=(proc,out,err)
    try:
        while pending or active:
            while pending and len(active)<workers: start(pending.pop(0))
            finished=[]
            for seed,(proc,out,err) in list(active.items()):
                rc=proc.poll()
                if rc is None: continue
                out.close();err.close();finished.append(seed)
                if rc!=0:
                    for other,(p,o,e) in active.items():
                        if other!=seed and p.poll() is None:p.terminate()
                    for other,(p,o,e) in active.items():
                        if other==seed:continue
                        try:p.wait(timeout=10)
                        except subprocess.TimeoutExpired:p.kill();p.wait()
                        if not o.closed:o.close()
                        if not e.closed:e.close()
                    raise RuntimeError(f"seed {seed} failed rc={rc}; active children terminated; partials preserved")
                completed.append(seed)
            for seed in finished:active.pop(seed,None)
            if not finished:time.sleep(.2)
    finally:
        for seed,(proc,out,err) in list(active.items()):
            if proc.poll() is None:proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            if not out.closed:out.close()
            if not err.closed:err.close()
    partials=sorted(output_root.glob('_partial_seed_*'))
    finals=[output_root/f"seed_{s}" for s in PANEL_SEEDS]
    arm_reports=[p/c/'observation_report.json' for p in finals for c in CONDITIONS]
    manifests=[p/'pair_manifest.json' for p in finals]
    if partials or not all(p.is_dir() for p in finals) or not all(p.is_file() for p in arm_reports) or not all(p.is_file() for p in manifests):
        raise RuntimeError("post-run completeness gate failed; assessment forbidden")
    return {"status":"raw_pairs_complete_assessment_not_run","requested_max_workers":int(max_workers),"resolved_max_workers":int(workers),"completed_pairs":len(completed),"arm_reports":len(arm_reports),"partial_pairs":len(partials)}


def main()->None:
    p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--output-root',required=True,type=Path);p.add_argument('--log-dir',required=True,type=Path);p.add_argument('--max-workers',required=True,type=int);a=p.parse_args()
    print(json.dumps(run_panel(target=a.target.resolve(),output_root=a.output_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=int(a.max_workers)),ensure_ascii=False))
if __name__=='__main__':main()
