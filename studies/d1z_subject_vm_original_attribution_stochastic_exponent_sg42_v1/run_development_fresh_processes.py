from __future__ import annotations
import argparse, os, subprocess, sys, time, shutil
from pathlib import Path

SEEDS=(42001,42002)
WORLDS=("exposure-causal","defense-causal")
RECODINGS=("rest-contained","signal-contained")
SCHEMES=("fixed-step","inverse-sqrt-feedback-count","inverse-three-quarter-feedback-count","inverse-feedback-count")

def main()->None:
    ap=argparse.ArgumentParser(description="SG-42 fresh-process development operator")
    ap.add_argument("--project",type=Path,default=Path("."))
    ap.add_argument("--output-root",type=Path,required=True)
    ap.add_argument("--max-workers",type=int,required=True)
    args=ap.parse_args()
    if args.max_workers<=0: raise ValueError("--max-workers must be positive")
    project=args.project.resolve();out=args.output_root.resolve();records=out/"records";runtime=out/"runtime"
    if out.exists(): shutil.rmtree(out)
    records.mkdir(parents=True);runtime.mkdir(parents=True);logs=out/"logs";logs.mkdir(parents=True)
    env=dict(os.environ);env["PYTHONPATH"]=str(project/"src")+(os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    tasks=[(s,w,r,k) for s in SEEDS for w in WORLDS for r in RECODINGS for k in SCHEMES]
    active=[];cursor=0
    while cursor<len(tasks) or active:
        while cursor<len(tasks) and len(active)<args.max_workers:
            seed,world,rec,scheme=tasks[cursor];cursor+=1
            cmd=[sys.executable,"-m","se.experiments.subject_vm_original_attribution_stochastic_exponent_sg42","run-record","--seed",str(seed),"--world",world,"--recoding",rec,"--scheme",scheme,"--output-root",str(out)]
            log_path=logs/f"{seed}__{world}__{rec}__{scheme}.stderr.log"
            log_handle=log_path.open("w",encoding="utf-8")
            active.append((seed,world,rec,scheme,log_path,log_handle,subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=log_handle,text=True)))
        remain=[]
        for seed,world,rec,scheme,log_path,log_handle,proc in active:
            rc=proc.poll()
            if rc is None: remain.append((seed,world,rec,scheme,log_path,log_handle,proc));continue
            log_handle.close()
            if rc!=0:
                err=log_path.read_text(encoding="utf-8",errors="replace") if log_path.exists() else ""
                raise RuntimeError(f"SG-42 record failed {seed}/{world}/{rec}/{scheme}: {err[-4000:]}")
        active=remain
        if active: time.sleep(0.05)
    cmd=[sys.executable,"-m","se.experiments.subject_vm_original_attribution_stochastic_exponent_sg42","assemble-development","--record-dir",str(records),"--output",str(out/"development_report.json")]
    subprocess.run(cmd,cwd=project,env=env,check=True)

if __name__=="__main__":main()
