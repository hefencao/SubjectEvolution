"""Process-isolated runner for fresh compact write-locus policy-gain worlds; never assesses science."""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
import subprocess, sys, time
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
from contract import RESULT_SUBDIR, WORLD_SEEDS, verify_target

def resolve_max_workers(requested:int, job_count:int)->int:
    if requested not in (0,16): raise ValueError("max-workers must be 0 or 16")
    return min(16,os.cpu_count() or 1,job_count) if requested==0 else min(16,job_count)

def run_panel(*,target:Path,output_root:Path,log_dir:Path,max_workers:int)->dict[str,int|str]:
    verify_target(project=PROJECT,target=target)
    if output_root.name!=RESULT_SUBDIR: raise ValueError("wrong result root")
    if output_root.exists() or log_dir.exists(): raise FileExistsError("formal output root and runner log-dir must both be absent")
    output_root.mkdir(parents=True); log_dir.mkdir(parents=True)
    jobs=list(WORLD_SEEDS); workers=resolve_max_workers(max_workers,len(jobs)); pending=list(jobs); active={}; completed=[]; failure=None
    try:
        while pending or active:
            while pending and len(active)<workers and failure is None:
                seed=pending.pop(0); out=(log_dir/f"world_{seed}.stdout.log").open("w",encoding="utf-8"); err=(log_dir/f"world_{seed}.stderr.log").open("w",encoding="utf-8")
                cmd=[sys.executable,str(STUDY/"run_probe.py"),"--target",str(target),"--result-root",str(output_root),"--world-seed",str(seed)]
                active[seed]=(subprocess.Popen(cmd,cwd=PROJECT,stdout=out,stderr=err,text=True),out,err)
            finished=[]
            for seed,(proc,out,err) in active.items():
                rc=proc.poll()
                if rc is None: continue
                out.close(); err.close(); finished.append(seed)
                if rc!=0 and failure is None: failure=(seed,int(rc))
                elif rc==0: completed.append(seed)
            for seed in finished: active.pop(seed,None)
            if failure is not None:
                for proc,_,_ in active.values(): proc.terminate()
                for proc,out,err in active.values():
                    try: proc.wait(timeout=10)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                    out.close(); err.close()
                active.clear(); break
            if pending or active: time.sleep(0.1)
    finally:
        for proc,out,err in active.values():
            if proc.poll() is None: proc.terminate()
            out.close(); err.close()
    if failure is not None: raise RuntimeError(f"child failed: world={failure[0]} rc={failure[1]}; no resume/rerun")
    finals=[p for p in output_root.iterdir() if p.is_dir() and p.name.startswith("world_")]; partials=list(output_root.glob("_partial_*"))
    reports=[p/"observation_report.json" for p in finals if (p/"observation_report.json").is_file()]; manifests=[p/"world_manifest.json" for p in finals if (p/"world_manifest.json").is_file()]
    if len(completed)!=len(jobs) or len(finals)!=len(jobs) or partials or len(reports)!=len(jobs) or len(manifests)!=len(jobs): raise RuntimeError("mechanical completeness gate failed; assessment forbidden")
    return {"status":"raw_worlds_complete_assessment_not_run","requested_max_workers":max_workers,"resolved_max_workers":workers,"completed_worlds":len(completed),"world_reports":len(reports),"world_manifests":len(manifests),"partial_worlds":0}

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--target",required=True,type=Path); p.add_argument("--output-root",required=True,type=Path); p.add_argument("--log-dir",required=True,type=Path); p.add_argument("--max-workers",required=True,type=int,choices=(0,16)); a=p.parse_args()
    print(json.dumps(run_panel(target=a.target.resolve(),output_root=a.output_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=int(a.max_workers)),ensure_ascii=False))
if __name__=="__main__": main()
