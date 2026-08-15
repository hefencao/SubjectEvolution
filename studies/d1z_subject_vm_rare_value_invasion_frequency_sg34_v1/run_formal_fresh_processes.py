#!/usr/bin/env python3
"""Fresh-process resumable SG-34 formal operator."""
from __future__ import annotations
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ARMS=("static-positive-rare","neutral-rare-sham","static-negative-rare")
PLACEMENTS=tuple(range(8))
SCHEMA="se-subject-vm-rare-value-invasion-frequency-sg34-fresh-process-execution-v1"

def valid(path: Path, seed: int, placement: int, arm: str) -> bool:
    try:
        d=json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return d.get("schema")=="se-subject-vm-rare-value-invasion-frequency-sg34-arm-v1" and int(d.get("seed",-1))==seed and int(d.get("placement_index",-1))==placement and d.get("arm")==arm

def run_one(project: Path, seed: int, placement: int, arm: str, path: Path) -> None:
    code=(
        "import json,os,pathlib; "
        "from se.experiments.subject_vm_rare_value_invasion_frequency_sg34 import _run_arm; "
        f"p=_run_arm(seed={seed},arm={arm!r},placement_index={placement}); "
        f"q=pathlib.Path({str(path)!r}); q.parent.mkdir(parents=True,exist_ok=True); "
        "t=q.with_suffix(q.suffix+'.tmp'); t.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8'); t.replace(q); os._exit(0)"
    )
    env=os.environ.copy(); env["PYTHONPATH"]=str(project/"src") + (os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    subprocess.run([sys.executable,"-c",code],cwd=project,env=env,check=True)

def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument("--project",required=True); ap.add_argument("--target",required=True); ap.add_argument("--output-root",required=True); ap.add_argument("--max-workers",type=int,required=True); args=ap.parse_args()
    project=Path(args.project).resolve(); target_path=(project/args.target).resolve() if not Path(args.target).is_absolute() else Path(args.target).resolve(); out=Path(args.output_root).resolve(); arms_dir=out/"arms"; arms_dir.mkdir(parents=True,exist_ok=True)
    target=json.loads(target_path.read_text(encoding="utf-8")); seeds=[int(v) for v in target["formal_seeds"]]
    jobs=[]; completed=[]
    for seed in seeds:
        for placement in PLACEMENTS:
            for arm in ARMS:
                path=arms_dir/f"seed_{seed}__placement_{placement}__{arm}.json"
                if valid(path,seed,placement,arm): completed.append(path.name)
                else: jobs.append((seed,placement,arm,path))
    workers=max(1,min(int(args.max_workers),len(jobs) or 1))
    if jobs:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs={pool.submit(run_one,project,*job):job for job in jobs}
            for fut in as_completed(futs):
                job=futs[fut]; fut.result(); completed.append(job[3].name)
    pending=[]
    for seed in seeds:
        for placement in PLACEMENTS:
            for arm in ARMS:
                path=arms_dir/f"seed_{seed}__placement_{placement}__{arm}.json"
                if not valid(path,seed,placement,arm): pending.append(path.name)
    execution={"schema":SCHEMA,"target":str(target_path),"completed":sorted(completed),"pending":sorted(pending),"max_workers":int(args.max_workers),"scientific_target_identity_input":False}
    (out/"execution.json").write_text(json.dumps(execution,ensure_ascii=False,indent=2),encoding="utf-8")
    if pending:
        print(json.dumps(execution,ensure_ascii=False,indent=2)); raise SystemExit(2)
    subprocess.run([sys.executable,"-m","se.experiments.subject_vm_rare_value_invasion_frequency_sg34","assemble-formal","--target",str(target_path),"--arm-dir",str(arms_dir),"--report-output",str(out/"sg34_formal_report.json"),"--assessment-output",str(out/"sg34_formal_assessment.json")],cwd=project,env={**os.environ,"PYTHONPATH":str(project/"src")},check=True)
    print(json.dumps(execution,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
