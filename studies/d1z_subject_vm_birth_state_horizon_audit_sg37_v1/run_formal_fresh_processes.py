#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def main() -> None:
    ap=argparse.ArgumentParser(description="Run frozen SG-37 600-tick horizon audit in fresh Python processes")
    ap.add_argument("--project",default=".")
    ap.add_argument("--target",required=True)
    ap.add_argument("--output-root",required=True)
    ap.add_argument("--max-workers",type=int,required=True)
    args=ap.parse_args()
    project=Path(args.project).resolve(); target_path=(project/args.target).resolve() if not Path(args.target).is_absolute() else Path(args.target)
    output=Path(args.output_root).resolve(); arms_dir=output/"arms"; arms_dir.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy(); env["PYTHONPATH"]=str(project/"src")
    verify=subprocess.run([sys.executable,"-m","se.experiments.subject_vm_birth_state_horizon_audit_sg37","verify-target","--target",str(target_path)],cwd=project,env=env,check=True,capture_output=True,text=True)
    target=json.loads(target_path.read_text(encoding="utf-8"))
    tasks=[]
    for seed in target["formal_seeds"]:
        for placement in target["placements"]:
            for arm in target["arms"]:
                dest=arms_dir/f"seed_{seed}__placement_{placement}__{arm}.json"
                tasks.append((int(seed),int(placement),str(arm),dest))
    def run_one(item):
        seed,placement,arm,dest=item
        runtime=arms_dir/f".runtime_{seed}_{placement}_{arm}"
        if runtime.exists(): shutil.rmtree(runtime)
        if dest.exists(): dest.unlink()
        cmd=[sys.executable,"-m","se.experiments.subject_vm_birth_state_horizon_audit_sg37","run-arm","--seed",str(seed),"--placement",str(placement),"--arm",arm,"--target",str(target_path),"--output",str(dest)]
        cp=subprocess.run(cmd,cwd=project,env=env,capture_output=True,text=True)
        if cp.returncode:
            raise RuntimeError(f"SG-37 arm failed {seed}/{placement}/{arm}: {cp.stderr[-2000:]}")
        return dest.name
    completed=[]
    with ThreadPoolExecutor(max_workers=max(1,args.max_workers)) as pool:
        futs=[pool.submit(run_one,t) for t in tasks]
        for fut in as_completed(futs):
            completed.append(fut.result())
            print(json.dumps({"completed":len(completed),"expected":len(tasks),"arm":completed[-1]},ensure_ascii=False),flush=True)
    report=output/"sg37_horizon_audit_report.json"
    subprocess.run([sys.executable,"-m","se.experiments.subject_vm_birth_state_horizon_audit_sg37","assemble","--target",str(target_path),"--arm-dir",str(arms_dir),"--output",str(report)],cwd=project,env=env,check=True)
    execution={"schema":"se-subject-vm-birth-state-horizon-audit-sg37-execution-v1","target_sha256":target["target_sha256"],"expected_worlds":len(tasks),"completed_worlds":len(completed),"max_workers":int(args.max_workers),"arm_files":sorted(completed)}
    (output/"execution.json").write_text(json.dumps(execution,ensure_ascii=False,indent=2),encoding="utf-8")

if __name__=="__main__": main()
