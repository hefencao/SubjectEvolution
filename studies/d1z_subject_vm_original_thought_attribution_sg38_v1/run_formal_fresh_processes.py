from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path


def main() -> None:
    parser=argparse.ArgumentParser(description="SG-38 fresh-process formal operator")
    parser.add_argument("--project",type=Path,default=Path("."))
    parser.add_argument("--target",type=Path,required=True)
    parser.add_argument("--output-root",type=Path,required=True)
    parser.add_argument("--max-workers",type=int,required=True)
    args=parser.parse_args()
    if args.max_workers <= 0: raise ValueError("--max-workers must be positive")
    project=args.project.resolve(); target=args.target.resolve(); out=args.output_root.resolve()
    env=dict(os.environ); env["PYTHONPATH"]=str(project/"src") + (os.pathsep+env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    verify=[sys.executable,"-m","se.experiments.subject_vm_original_thought_attribution_sg38","verify-target","--project",str(project),"--target",str(target)]
    subprocess.run(verify,cwd=project,env=env,check=True)
    payload=json.loads(target.read_text(encoding="utf-8"))
    worlds=("exposure-causal","defense-causal"); recodings=("rest-contained","signal-contained")
    arms=("intact","causal-recall-cut","noncausal-recall-cut","zero-value","plasticity-write-cut")
    tasks=[(int(seed),world,recoding,arm) for seed in payload["formal_seeds"] for world in worlds for recoding in recodings for arm in arms]
    (out/"records").mkdir(parents=True,exist_ok=True); (out/"runtime").mkdir(parents=True,exist_ok=True)
    active=[]; cursor=0
    while cursor < len(tasks) or active:
        while cursor < len(tasks) and len(active) < args.max_workers:
            seed,world,recoding,arm=tasks[cursor]; cursor+=1
            key=f"{seed}__{world}__{recoding}__{arm}"; record=out/"records"/f"{key}.json"
            if record.exists(): continue
            runtime=out/"runtime"/key
            if runtime.exists():
                import shutil; shutil.rmtree(runtime)
            cmd=[sys.executable,"-m","se.experiments.subject_vm_original_thought_attribution_sg38","run-record","--project",str(project),"--target",str(target),"--output-root",str(out),"--seed",str(seed),"--world",world,"--recoding",recoding,"--arm",arm]
            active.append((key,subprocess.Popen(cmd,cwd=project,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)))
        remaining=[]
        for key,proc in active:
            rc=proc.poll()
            if rc is None:
                remaining.append((key,proc)); continue
            stderr=proc.stderr.read() if proc.stderr else ""
            if rc != 0: raise RuntimeError(f"SG-38 formal record failed {key}: {stderr[-4000:]}")
        active=remaining
        if active: time.sleep(0.05)
    assemble=[sys.executable,"-m","se.experiments.subject_vm_original_thought_attribution_sg38","assemble-formal","--project",str(project),"--target",str(target),"--output-root",str(out)]
    subprocess.run(assemble,cwd=project,env=env,check=True)

if __name__ == "__main__": main()
